# Skill: /init

Initialize a new probe for a target repository.

## Input
- `$REPO_URL` — GitHub URL or local path of the target repo
- Optional: `$PROBE_NAME` — short name (defaults to repo name)

## Steps

1. **Analyze the repo**
   - Read README, docs/, examples/, CONTRIBUTING.md
   - Identify: language, build system, key public APIs, existing examples
   - Identify hardware requirements (GPU, special libs)

2. **Draft probe.yaml**
   - Fill in `repo`, `name`, `build`, `install`, `api_surface`, `coverage_goals`
   - Use probe.schema.yaml as reference
   - Save to `probes/<name>/probe.yaml`
   - **Stop and show to user for review before continuing**

3. **After user approves probe.yaml**
   - Create directory structure:
     ```
     probes/<name>/
       probe.yaml
       usecases/
       results/
       run_all.py        # copy from templates/run_all.py
     ```

4. **Design use cases**
   - One use case per `coverage_goal` entry, plus any obvious gaps
   - Each use case: standalone, exercises a distinct API path, exit 0/1
   - Name pattern: `NN-short-description/run.py` (NN = 01, 02, ...)
   - Copy `templates/usecase.py` as scaffold, then implement
   - Prefer real models/data over mocks
   - Include correctness checks where possible (compare against reference)

5. **Verify environment**
   - Run `build.steps` from probe.yaml
   - `pip install` the `install` list
   - Confirm imports work with a quick smoke test

6. **Run use cases once**
   - `python run_all.py` from the probe directory
   - Fix any obvious import / path errors (not logic bugs)
   - Do not fix failures that look like target repo bugs — log them instead

## Output
- `probes/<name>/` fully populated
- At least one successful `run_all.py` run with results in `results/run_log.jsonl`
