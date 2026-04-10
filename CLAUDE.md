# repo-probe

Automated e2e sandbox testing framework for OSS repositories.

## What this is

Given a target repository, repo-probe:
1. Designs end-to-end use cases covering its key API surface
2. Runs them automatically
3. Classifies failures as target repo bugs vs. sandbox bugs
4. Produces a structured `bugs.jsonl` for human review

Filing PRs from bugs.jsonl is a deliberate manual step — not automated.

## Directory layout

```
probes/<name>/          # one directory per target repo (kept private)
  probe.yaml            # repo metadata, build instructions, coverage goals
  usecases/
    NN-name/
      run.py            # self-contained, exits 0 on pass / non-zero on fail
  results/
    run_log.jsonl       # raw test results
    bugs.jsonl          # classified bug reports
  run_all.py            # standard runner (copied from templates/)

skills/
  init.md               # /init skill: onboard a new target repo
  run.md                # /run skill: execute use cases
  diagnose.md           # /diagnose skill: classify failures → bugs.jsonl

templates/
  run_all.py            # standard runner template
  usecase.py            # use case scaffold

probe.schema.yaml       # probe.yaml field reference
```

## Skills

| Skill | What it does |
|---|---|
| `/init <repo_url>` | Analyze repo, draft probe.yaml, scaffold use cases, first run |
| `/run [tags]` | Run use cases, update run_log.jsonl |
| `/diagnose [case_id]` | Classify failures, write bugs.jsonl entries |

## Use case contract

Every `usecases/NN-name/run.py` must:
- Be self-contained (no shared state with other cases)
- Exit 0 on success, non-zero on any failure
- Print enough output to diagnose failures without re-running

## bugs.jsonl schema

```json
{
  "id": "<probe>-<NNN>",
  "timestamp": "<iso8601>",
  "usecase": "<case dir>",
  "error_summary": "<one line>",
  "category": "target_repo_bug | sandbox_bug | env_issue | invalid_usecase | ambiguous",
  "severity": "critical | high | medium | low",
  "root_cause": {
    "file": "relative/path",
    "line": 42,
    "description": "..."
  },
  "fix_hint": "...",
  "fix_applied": false,
  "reproducible": true
}
```

## Probe visibility

- This framework repo: **public**
- `probes/` contents (target-specific use cases and results): **private** — keep in a separate private repo or add `probes/` to .gitignore
