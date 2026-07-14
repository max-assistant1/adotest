#!/usr/bin/env python3
"""
NYC TLC Yellow Taxi -> Microsoft Fabric Lakehouse (OneLake) loader.

Run this locally. It downloads NYC yellow cab trip data (monthly parquet
files published by NYC TLC) plus the dimension tables, caches them on disk,
and uploads everything to the Files/ area of a Fabric Lakehouse via the
OneLake ADLS Gen2 endpoint.

After upload, promote Files -> Delta Tables with the one-cell Fabric
notebook snippet in FABRIC_DATA_AGENT_KIT.md (section "Step 2").

Prerequisites (local machine):
    pip install azure-identity azure-storage-file-datalake requests pandas pyarrow
    az login              # or let InteractiveBrowserCredential open a browser

Permissions: your account needs Contributor (or higher) on the target
Fabric workspace to write to OneLake.

Usage:
    python nyc_taxi_to_fabric.py                          # uses CONFIG below
    python nyc_taxi_to_fabric.py --start 2023-01 --end 2025-12
    python nyc_taxi_to_fabric.py --dry-run                # download+validate only, no upload
    python nyc_taxi_to_fabric.py --skip-download          # re-upload from local cache

Data source: https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page
Files are ~45-60 MB per month for yellow taxi; the default 36-month range
(2023-2025) is roughly 2 GB total download + upload, so run it on a decent
connection and expect ~15-45 min end to end. The local cache means an
interrupted run resumes where it left off.

Schema drift across years (handled in the Fabric notebook load, not here):
  - airport_fee column casing flips between files (Airport_fee/airport_fee)
  - cbd_congestion_fee only exists from 2025-01 (NYC congestion pricing)
"""

import argparse
import calendar
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd
import requests

# ============================================================================
# CONFIG -- edit these before running at work
# ============================================================================

# --- Source: which dataset and which months -------------------------------
DATASET = "yellow"          # yellow | green | fhv | fhvhv  (kit assumes yellow)
START_MONTH = "2023-01"     # inclusive, YYYY-MM
END_MONTH = "2025-12"       # inclusive, YYYY-MM

# --- Target sink: your Fabric Lakehouse ------------------------------------
# Workspace: display name usually works; if it contains special characters
# or you get 404s, use the workspace GUID from the Fabric URL instead
# (https://app.fabric.microsoft.com/groups/<WORKSPACE_GUID>/...).
FABRIC_WORKSPACE = "<YOUR-WORKSPACE-NAME-OR-GUID>"
FABRIC_LAKEHOUSE = "<YOUR-LAKEHOUSE-NAME>"          # without .Lakehouse suffix
ONELAKE_ACCOUNT_URL = "https://onelake.dfs.fabric.microsoft.com"

# Folder layout inside the lakehouse Files/ area
REMOTE_TRIPS_DIR = "raw/nyc_taxi/trips"    # -> Files/raw/nyc_taxi/trips/
REMOTE_DIMS_DIR = "raw/nyc_taxi/dims"      # -> Files/raw/nyc_taxi/dims/

# --- Local cache ------------------------------------------------------------
LOCAL_CACHE_DIR = Path.home() / "nyc_taxi_cache"

# --- TLC published endpoints (no auth required) -----------------------------
TLC_TRIP_URL = "https://d37ci6vzurychx.cloudfront.net/trip-data/{dataset}_tripdata_{ym}.parquet"
TLC_ZONE_LOOKUP_URL = "https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv"

# ============================================================================
# Dimension tables. Zone lookup is downloaded from TLC; the code dimensions
# below come from the TLC yellow-taxi data dictionary and are generated
# locally so the data agent can answer in business terms instead of codes.
# ============================================================================

DIM_PAYMENT_TYPE = pd.DataFrame(
    {
        "payment_type": [0, 1, 2, 3, 4, 5, 6],
        "payment_desc": [
            "Flex Fare trip",
            "Credit card",
            "Cash",
            "No charge",
            "Dispute",
            "Unknown",
            "Voided trip",
        ],
    }
)

DIM_RATE_CODE = pd.DataFrame(
    {
        "rate_code_id": [1, 2, 3, 4, 5, 6, 99],
        "rate_code_desc": [
            "Standard rate",
            "JFK",
            "Newark",
            "Nassau or Westchester",
            "Negotiated fare",
            "Group ride",
            "Unknown",
        ],
    }
)

DIM_VENDOR = pd.DataFrame(
    {
        "vendor_id": [1, 2, 6, 7],
        "vendor_name": [
            "Creative Mobile Technologies",
            "Curb Mobility (VeriFone)",
            "Myle Technologies",
            "Helix",
        ],
    }
)


def month_range(start_ym: str, end_ym: str) -> list[str]:
    """Inclusive list of YYYY-MM strings from start to end."""
    sy, sm = (int(x) for x in start_ym.split("-"))
    ey, em = (int(x) for x in end_ym.split("-"))
    if (sy, sm) > (ey, em):
        sys.exit(f"START_MONTH {start_ym} is after END_MONTH {end_ym}")
    months, y, m = [], sy, sm
    while (y, m) <= (ey, em):
        months.append(f"{y:04d}-{m:02d}")
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return months


def build_dim_date(start_ym: str, end_ym: str) -> pd.DataFrame:
    """Calendar dimension covering the requested range (for the semantic model)."""
    ey, em = (int(x) for x in end_ym.split("-"))
    last_day = calendar.monthrange(ey, em)[1]
    dates = pd.date_range(f"{start_ym}-01", f"{end_ym}-{last_day}", freq="D")
    return pd.DataFrame(
        {
            "date": dates,
            "year": dates.year,
            "month": dates.month,
            "month_name": dates.strftime("%B"),
            "day": dates.day,
            "day_of_week": dates.dayofweek + 1,       # 1 = Monday
            "day_name": dates.strftime("%A"),
            "is_weekend": dates.dayofweek >= 5,
            "year_month": dates.strftime("%Y-%m"),
        }
    )


def download(url: str, dest: Path, retries: int = 3) -> Path:
    """Stream a URL to disk with retry; skips if already cached."""
    if dest.exists() and dest.stat().st_size > 0:
        print(f"  cached   {dest.name} ({dest.stat().st_size / 1e6:.1f} MB)")
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(1, retries + 1):
        try:
            print(f"  download {url}")
            with requests.get(url, stream=True, timeout=120) as r:
                r.raise_for_status()
                tmp = dest.with_suffix(dest.suffix + ".part")
                with open(tmp, "wb") as f:
                    for chunk in r.iter_content(chunk_size=1 << 20):
                        f.write(chunk)
                tmp.rename(dest)
            print(f"  saved    {dest.name} ({dest.stat().st_size / 1e6:.1f} MB)")
            return dest
        except requests.RequestException as e:
            print(f"  attempt {attempt}/{retries} failed: {e}")
            if attempt == retries:
                raise
            time.sleep(5 * attempt)
    raise RuntimeError("unreachable")


def validate_parquet(path: Path) -> int:
    """Return row count from parquet metadata (cheap sanity check)."""
    import pyarrow.parquet as pq

    n = pq.ParquetFile(path).metadata.num_rows
    print(f"  validate {path.name}: {n:,} rows")
    return n


@dataclass
class OneLakeSink:
    workspace: str
    lakehouse: str
    account_url: str = ONELAKE_ACCOUNT_URL
    _fs: object = field(default=None, repr=False)

    def connect(self):
        from azure.identity import DefaultAzureCredential
        from azure.storage.filedatalake import DataLakeServiceClient

        # DefaultAzureCredential picks up `az login`; falls back to browser
        # via exclude flags if needed. In locked-down corp environments run:
        #   az login --tenant <your-tenant-id>
        cred = DefaultAzureCredential(exclude_interactive_browser_credential=False)
        svc = DataLakeServiceClient(account_url=self.account_url, credential=cred)
        self._fs = svc.get_file_system_client(self.workspace)
        return self

    def upload(self, local: Path, remote_rel: str, overwrite: bool = True):
        """Upload a local file to <Lakehouse>.Lakehouse/Files/<remote_rel>."""
        remote = f"{self.lakehouse}.Lakehouse/Files/{remote_rel}"
        fc = self._fs.get_file_client(remote)
        size_mb = local.stat().st_size / 1e6
        print(f"  upload   {local.name} -> {remote} ({size_mb:.1f} MB)")
        with open(local, "rb") as f:
            fc.upload_data(f, overwrite=overwrite, timeout=600)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--start", default=START_MONTH, help="first month YYYY-MM")
    ap.add_argument("--end", default=END_MONTH, help="last month YYYY-MM")
    ap.add_argument("--dataset", default=DATASET, help="yellow|green|fhv|fhvhv")
    ap.add_argument("--workspace", default=FABRIC_WORKSPACE)
    ap.add_argument("--lakehouse", default=FABRIC_LAKEHOUSE)
    ap.add_argument("--dry-run", action="store_true", help="download + validate only, no upload")
    ap.add_argument("--skip-download", action="store_true", help="upload from cache only")
    args = ap.parse_args()

    months = month_range(args.start, args.end)
    cache = LOCAL_CACHE_DIR
    print(f"Dataset: {args.dataset} | Months: {months[0]}..{months[-1]} ({len(months)} files)")
    print(f"Cache:   {cache}")

    # --- 1. Download trip files ---------------------------------------------
    trip_files: list[Path] = []
    for ym in months:
        dest = cache / "trips" / f"{args.dataset}_tripdata_{ym}.parquet"
        if not args.skip_download:
            download(TLC_TRIP_URL.format(dataset=args.dataset, ym=ym), dest)
            validate_parquet(dest)
        trip_files.append(dest)

    # --- 2. Build dimension files -------------------------------------------
    dims_dir = cache / "dims"
    dims_dir.mkdir(parents=True, exist_ok=True)

    zone_csv = download(TLC_ZONE_LOOKUP_URL, dims_dir / "taxi_zone_lookup.csv")
    dim_zone = pd.read_csv(zone_csv).rename(
        columns={"LocationID": "location_id", "Borough": "borough",
                 "Zone": "zone", "service_zone": "service_zone"}
    )

    dim_files: dict[str, pd.DataFrame] = {
        "dim_zone": dim_zone,
        "dim_payment_type": DIM_PAYMENT_TYPE,
        "dim_rate_code": DIM_RATE_CODE,
        "dim_vendor": DIM_VENDOR,
        "dim_date": build_dim_date(args.start, args.end),
    }
    for name, df in dim_files.items():
        out = dims_dir / f"{name}.parquet"
        df.to_parquet(out, index=False)
        print(f"  dim      {name}: {len(df):,} rows -> {out.name}")

    if args.dry_run:
        print("\nDry run complete - nothing uploaded.")
        return

    # --- 3. Upload to OneLake -----------------------------------------------
    if "<YOUR-" in args.workspace or "<YOUR-" in args.lakehouse:
        sys.exit(
            "\nSet FABRIC_WORKSPACE and FABRIC_LAKEHOUSE in the CONFIG block "
            "(or pass --workspace/--lakehouse) before uploading."
        )

    print(f"\nConnecting to OneLake: workspace={args.workspace} lakehouse={args.lakehouse}")
    sink = OneLakeSink(args.workspace, args.lakehouse).connect()

    for f in trip_files:
        sink.upload(f, f"{REMOTE_TRIPS_DIR}/{f.name}")
    for name in dim_files:
        sink.upload(dims_dir / f"{name}.parquet", f"{REMOTE_DIMS_DIR}/{name}.parquet")

    print(
        "\nDone. Next: open a Fabric notebook attached to the lakehouse and run"
        "\nthe 'Files -> Tables' cell from FABRIC_DATA_AGENT_KIT.md (Step 2)."
        "\nData agents can only see lakehouse TABLES, not files."
    )


if __name__ == "__main__":
    main()
