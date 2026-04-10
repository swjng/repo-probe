# repo-probe

Automated end-to-end sandbox testing framework for OSS repositories.

Given a target repo, repo-probe designs use cases covering its key API surface, runs them, and classifies failures into a structured bug log — without touching the target repo's own test suite.

## How it works

```
/init <repo_url>   →   probe.yaml + use cases scaffolded
/run               →   use cases executed → run_log.jsonl
/diagnose          →   failures classified → bugs.jsonl
                   →   human reviews bugs.jsonl → decides which to upstream
```

Designed to be used with [Claude Code](https://claude.ai/code). The three skills (`init`, `run`, `diagnose`) in `skills/` are instructions that Claude follows as slash commands.

## Usage

```bash
# In Claude Code, from this directory:
/init https://github.com/owner/repo
/run
/diagnose
```

## Structure

```
skills/           # /init, /run, /diagnose instructions
templates/        # run_all.py runner, use case scaffold
probe.schema.yaml # probe.yaml field reference
probes/           # target-specific (kept private, gitignored)
```

## Design principles

- **Repo-agnostic**: works for any language or build system via `probe.yaml`
- **Use case contract**: `run.py` exits 0/non-zero, nothing else required
- **No auto-PR**: `bugs.jsonl` is the output; filing upstream is a manual decision
- **Public framework, private usage**: `probes/` is gitignored

## bugs.jsonl

Each failure produces a structured entry:

```json
{
  "id": "myrepo-001",
  "category": "target_repo_bug",
  "severity": "high",
  "root_cause": { "file": "src/foo.py", "line": 42, "description": "..." },
  "fix_hint": "...",
  "fix_applied": false
}
```
