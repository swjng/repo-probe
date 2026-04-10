# Skill: /diagnose

Analyze failures from the run log and write structured bug entries to bugs.jsonl.

## Input
- Optional: `$CASE_ID` — diagnose a specific case (default: all FAIL/ERROR entries not yet in bugs.jsonl)
- Optional: `$PROBE_NAME`

## Steps

1. **Load failures**
   - Read `results/run_log.jsonl`
   - Filter entries with status != PASS
   - Skip cases already in `results/bugs.jsonl`

2. **For each failure, trace root cause**
   - Read the full stdout + stderr
   - Read the use case `run.py`
   - Follow the traceback: identify the exact file and line where the error originates
   - Ask: is this failure in...
     - **sandbox code** (use case run.py has a bug) → category: `sandbox_bug`
     - **target repo code** (bug in the repo being tested) → category: `target_repo_bug`
     - **environment** (missing dep, version mismatch) → category: `env_issue`
     - **test design** (use case exercises unsupported behavior) → category: `invalid_usecase`

3. **Classify severity**
   - `critical`: crash / abort, no workaround
   - `high`: wrong results or API broken in documented use
   - `medium`: works with workaround, or edge case
   - `low`: cosmetic / performance only

4. **Write bugs.jsonl entry**
   ```json
   {
     "id": "<probe>-<NNN>",
     "timestamp": "<iso8601>",
     "usecase": "<case dir>",
     "error_summary": "<one line>",
     "category": "target_repo_bug | sandbox_bug | env_issue | invalid_usecase",
     "severity": "critical | high | medium | low",
     "root_cause": {
       "file": "relative/path/to/file.py",
       "line": 42,
       "description": "what is wrong and why"
     },
     "fix_hint": "what needs to change",
     "fix_applied": false,
     "reproducible": true
   }
   ```
   - Append to `results/bugs.jsonl`

5. **Report**
   - Print summary table of classified bugs
   - For `target_repo_bug` entries: note that these are candidates for upstream PRs
   - For `sandbox_bug` entries: fix them immediately (they are in our code)
   - For `env_issue` entries: attempt to fix (pip install, version pin)

## Notes
- Do NOT automatically file PRs. bugs.jsonl is the artifact; filing is a manual decision.
- If the root cause requires reading deep target repo source, do it — accuracy matters more than speed.
- If classification is ambiguous, mark `category: "ambiguous"` and explain in `fix_hint`.
