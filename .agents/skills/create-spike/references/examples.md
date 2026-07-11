# Create Spike — Worked Examples

> **Global context (from [SKILL.md](../SKILL.md)).** Each example ends with a
> **Spike** work item whose HTML description (from `workitem-templating`) holds
> the full investigation, tagged `review-ready`, with no follow-up comment. File
> paths below are illustrative — the reviewer supplies the real ones.

## Feature spike

User says: "Add rate limiting to the public API"

1. Problem is clear enough — investigate the request-handling path.
2. Fire `principal-engineer-reviewer`:
   - Finds the request entry point and middleware stack.
   - Reads how requests are dispatched and where a limiter could hook in.
   - Checks for an existing throttling/quota abstraction to reuse.
   - Identifies the exact insertion point and the config surface needed.
   - Assesses: Medium complexity, High confidence, ~5 files.
3. Confirm the `Spike` type exists; the only tag is `review-ready`.
4. Create Spike work item: `feat: add rate limiting to the public API` — the HTML
   description includes both the summary and the full investigation (code
   references, architecture context, alternative approaches, test considerations).
5. Report: "Created Spike #123. The investigation found no existing throttling
   layer; the proposed approach adds middleware with per-client limits.
   Cache-eviction policy is flagged as an open question. Review it and use
   `build-from-workitem` when ready."

## Bug investigation spike

User says: "The retry logic in the HTTP client is too aggressive — I'm seeing
cascading failures under load"

1. Problem is clear enough — investigate retry behavior in the client.
2. Fire `principal-engineer-reviewer`:
   - Finds the retry configuration and the retry loop.
   - Reads the backoff strategy and timeout settings.
   - Checks for circuit-breaker logic.
   - Maps the failure-propagation path; identifies retries fire without backoff
     jitter, causing a thundering herd.
   - Assesses: Low complexity, High confidence, ~2 files.
3. Confirm the `Spike` type; tag `review-ready`.
4. Create Spike work item: `fix: HTTP client retry logic causes cascading
   failures under load` — description includes the retry code references, the
   current-behavior trace, and a comparison to standard backoff patterns.
5. Report: "Created Spike #124. Retries happen without jitter or circuit
   breaking, which amplifies failures under load. Straightforward fix. Review
   and use `build-from-workitem` when ready."

## Performance / refactoring spike

User says: "Response serialization is getting slow for large payloads — can we
cache the compiled serializers?"

1. Problem is clear — investigate the serialization path.
2. Fire `principal-engineer-reviewer`:
   - Reads the serialization pipeline end to end.
   - Measures where serializers are built (per-request vs. cached).
   - Checks for an existing caching layer.
   - Identifies that serializers are rebuilt on every request.
   - Assesses: Medium complexity, Medium confidence (cache invalidation is a
     design decision), ~4 files.
3. Confirm the `Spike` type; tag `review-ready`.
4. Create Spike work item: `perf: cache compiled serializers to reduce
   serialization latency` — description includes the build hot path, the
   per-request overhead, and cache-invalidation strategies with trade-offs.
5. Report: "Created Spike #125. Serializers are rebuilt per-request with no
   caching. The main design decision is the invalidation strategy — flagged as an
   open question. Review and use `build-from-workitem` when ready."
