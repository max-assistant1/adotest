# Build the two semantic models for the Metro Mobility scenario — as code.
#
# RUN THIS IN A FABRIC NOTEBOOK (paste the whole file into one cell, or split
# at the "# %%" markers). It replaces the click-path in the kit doc's old
# Step 3/4: creates two Direct Lake semantic models over the lakehouse tables,
# then adds relationships, measures, a date table, and an RLS role via TOM
# (semantic-link-labs). Rerunnable: measures/relationships/roles are only
# added if missing.
#
# Prereq: the lakehouse tables exist (kit doc Step 2 ran successfully).

# %% ------------------------------------------------------------------------
%pip install -U semantic-link-labs

# %% ------------------------------------------------------------------------
import sempy_labs as labs
from sempy_labs.directlake import generate_direct_lake_semantic_model
from sempy_labs.tom import connect_semantic_model
import sempy.fabric as fabric

LAKEHOUSE = "NycTaxiLH"          # your lakehouse name
WORKSPACE = None                 # None = current workspace, or set a name/GUID

MODEL_REVENUE = "Taxi Revenue"
MODEL_QUALITY = "Service Quality"

RLS_ROLE = "ManhattanOnly"       # for the identity/RLS security test (#21)


def model_exists(name: str) -> bool:
    df = fabric.list_datasets(workspace=WORKSPACE)
    return name in df["Dataset Name"].values


# %% -------- 1. Create the two Direct Lake models (tables only, no logic) ---
if not model_exists(MODEL_REVENUE):
    generate_direct_lake_semantic_model(
        dataset=MODEL_REVENUE,
        tables=["fact_trip", "dim_zone", "dim_date", "dim_payment_type"],
        source=LAKEHOUSE,
        source_type="Lakehouse",
        workspace=WORKSPACE,
        refresh=True,
    )
    print(f"created '{MODEL_REVENUE}'")

if not model_exists(MODEL_QUALITY):
    generate_direct_lake_semantic_model(
        dataset=MODEL_QUALITY,
        tables=["fact_trip", "dim_zone", "dim_date", "dim_rate_code"],
        source=LAKEHOUSE,
        source_type="Lakehouse",
        workspace=WORKSPACE,
        refresh=True,
    )
    print(f"created '{MODEL_QUALITY}'")


# %% -------- 2. Shared helpers ----------------------------------------------
# Relationships used by both models. Same star schema, different measure sets.
RELATIONSHIPS = [
    # (from_table, from_column, to_table, to_column)
    ("fact_trip", "pickup_location_id", "dim_zone", "location_id"),
    ("fact_trip", "pickup_date",        "dim_date", "date"),
]
REL_REVENUE = RELATIONSHIPS + [("fact_trip", "payment_type", "dim_payment_type", "payment_type")]
REL_QUALITY = RELATIONSHIPS + [("fact_trip", "rate_code_id", "dim_rate_code", "rate_code_id")]

CURRENCY = "$#,0.00"
PERCENT = "0.0%"
INT = "#,0"

# Finance layer: the measure definitions ARE the governed business logic.
MEASURES_REVENUE = [
    # (name, DAX, format, display_folder)
    ("Total Revenue", "SUM(fact_trip[total_amount])", CURRENCY, "Revenue"),
    ("Trip Count", "COUNTROWS(fact_trip)", INT, "Volume"),
    ("Avg Fare", "AVERAGE(fact_trip[fare_amount])", CURRENCY, "Revenue"),
    ("Total Tips", "SUM(fact_trip[tip_amount])", CURRENCY, "Tips"),
    ("Tip Pct", "DIVIDE([Total Tips], SUM(fact_trip[fare_amount]))", PERCENT, "Tips"),
    ("Revenue per Mile", "DIVIDE([Total Revenue], SUM(fact_trip[trip_distance_miles]))", CURRENCY, "Revenue"),
    ("Congestion Surcharge Total", "SUM(fact_trip[congestion_surcharge])", CURRENCY, "Surcharges"),
    # NYC CBD congestion pricing went live 2025-01-05; column is null before 2025.
    ("CBD Congestion Fee Total", "SUM(fact_trip[cbd_congestion_fee])", CURRENCY, "Surcharges"),
    ("Card Revenue Share",
     "DIVIDE(CALCULATE([Total Revenue], dim_payment_type[payment_desc] = \"Credit card\"), [Total Revenue])",
     PERCENT, "Payment Mix"),
    # Time intelligence (needs dim_date marked as date table, done below)
    ("Revenue PY", "CALCULATE([Total Revenue], SAMEPERIODLASTYEAR(dim_date[date]))", CURRENCY, "Time Intelligence"),
    ("Revenue YoY Pct", "DIVIDE([Total Revenue] - [Revenue PY], [Revenue PY])", PERCENT, "Time Intelligence"),
    ("Trips PY", "CALCULATE([Trip Count], SAMEPERIODLASTYEAR(dim_date[date]))", INT, "Time Intelligence"),
    ("Trips YoY Pct", "DIVIDE([Trip Count] - [Trips PY], [Trips PY])", PERCENT, "Time Intelligence"),
]

MEASURES_QUALITY = [
    ("Trip Count", "COUNTROWS(fact_trip)", INT, None),
    ("Avg Trip Duration Min", "AVERAGE(fact_trip[trip_duration_min])", "#,0.0", None),
    ("Avg Trip Distance Miles", "AVERAGE(fact_trip[trip_distance_miles])", "#,0.00", None),
    ("Avg Speed Mph",
     "DIVIDE(SUM(fact_trip[trip_distance_miles]), SUM(fact_trip[trip_duration_min]) / 60)",
     "#,0.0", None),
    ("Airport Trip Count",
     "CALCULATE([Trip Count], dim_zone[zone] IN {\"JFK Airport\", \"LaGuardia Airport\"})",
     INT, None),
    ("Airport Trip Share", "DIVIDE([Airport Trip Count], [Trip Count])", PERCENT, None),
    ("Long Trip Share",
     "DIVIDE(CALCULATE([Trip Count], fact_trip[trip_distance_miles] > 10), [Trip Count])",
     PERCENT, None),
]


def configure_model(dataset, relationships, measures, rls_role=None):
    """Idempotently add relationships, measures, date table, and RLS to a model."""
    with connect_semantic_model(dataset=dataset, workspace=WORKSPACE, readonly=False) as tom:
        # changes are saved automatically when the context manager exits

        existing_rels = {
            (r.FromTable.Name, r.FromColumn.Name, r.ToTable.Name, r.ToColumn.Name)
            for r in tom.model.Relationships
        }
        for ft, fc, tt, tc in relationships:
            if (ft, fc, tt, tc) not in existing_rels:
                tom.add_relationship(
                    from_table=ft, from_column=fc,
                    to_table=tt, to_column=tc,
                    from_cardinality="Many", to_cardinality="One",
                )
                print(f"  [{dataset}] relationship {ft}[{fc}] -> {tt}[{tc}]")

        # mark dim_date as the date table so SAMEPERIODLASTYEAR etc. work
        try:
            tom.mark_as_date_table(table_name="dim_date", column_name="date")
        except Exception as e:
            print(f"  [{dataset}] mark_as_date_table skipped: {e}")

        existing_measures = {m.Name for m in tom.all_measures()}
        for name, dax, fmt, folder in measures:
            if name not in existing_measures:
                tom.add_measure(
                    table_name="fact_trip",
                    measure_name=name,
                    expression=dax,
                    format_string=fmt,
                    display_folder=folder,
                )
                print(f"  [{dataset}] measure {name}")

        if rls_role and rls_role not in {r.Name for r in tom.model.Roles}:
            tom.add_role(role_name=rls_role, model_permission="Read",
                         description="Security test: sees Manhattan pickups only")
            tom.set_rls(
                role_name=rls_role,
                table_name="dim_zone",
                filter_expression='dim_zone[borough] = "Manhattan"',
            )
            print(f"  [{dataset}] RLS role {rls_role}")


# %% -------- 3. Apply logic to both models ----------------------------------
configure_model(MODEL_REVENUE, REL_REVENUE, MEASURES_REVENUE, rls_role=RLS_ROLE)
configure_model(MODEL_QUALITY, REL_QUALITY, MEASURES_QUALITY)

print("\nDone. Remaining manual steps:")
print(f" 1. Assign your test account to the '{RLS_ROLE}' role")
print(f"    ('{MODEL_REVENUE}' -> Security in the workspace UI).")
print(" 2. Grant your test colleagues Read on both models (that's all a")
print("    data agent needs - no Build, no workspace role).")
print(" 3. Add both models as sources on the data agent.")

# NOTE semantic-link-labs evolves quickly; this was written against the 0.13+
# API (https://semantic-link-labs.readthedocs.io). If set_rls or
# mark_as_date_table is missing in your runtime's version, upgrade the
# package or do those two steps in the model UI - everything else is stable.
