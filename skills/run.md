# Skill: /run

Run use cases for a probe and update the run log.

## Input
- Optional: `$PROBE_NAME` — which probe to run (if multiple probes exist)
- Optional: `$CASE_TAGS` — space-separated tags to filter (e.g. `01 03`)

## Steps

1. **Locate probe**
   - If `$PROBE_NAME` given: use `probes/<name>/`
   - If only one probe exists: use it
   - If ambiguous: ask user

2. **Run**
   ```
   python run_all.py [$CASE_TAGS] --timeout 600
   ```
   - Stream output to terminal
   - Results automatically appended to `results/run_log.jsonl`

3. **Report**
   - Print summary table (case | status | time)
   - List any failures with last 5 lines of stderr
   - If failures exist, suggest: "Run `/diagnose` to classify failures"

## Output
- `results/run_log.jsonl` updated with new entries
- Summary printed to terminal
