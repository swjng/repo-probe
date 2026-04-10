"""Standard test runner — copied into each probe's root by /init.

Usage:
    python run_all.py                   # run all use cases
    python run_all.py 01 03             # run cases matching tags
    python run_all.py --loop 1800       # re-run every 30 min
    python run_all.py --timeout 300     # per-case timeout (seconds)
"""

import argparse
import json
import os
import subprocess
import sys
import time
import traceback
from datetime import datetime, timezone

USECASES_DIR = os.path.join(os.path.dirname(__file__), "usecases")
RESULTS_DIR = os.path.join(os.path.dirname(__file__), "results")
RUN_LOG = os.path.join(RESULTS_DIR, "run_log.jsonl")


def discover(tags=None):
    cases = []
    for d in sorted(os.listdir(USECASES_DIR)):
        path = os.path.join(USECASES_DIR, d)
        if not os.path.isdir(path):
            continue
        if not os.path.exists(os.path.join(path, "run.py")):
            continue
        if tags and not any(t in d for t in tags):
            continue
        cases.append(d)
    return cases


def run_case(case, timeout=600):
    run_py = os.path.join(USECASES_DIR, case, "run.py")
    t0 = time.perf_counter()
    try:
        r = subprocess.run(
            [sys.executable, run_py],
            cwd=os.path.join(USECASES_DIR, case),
            capture_output=True,
            text=True,
            timeout=timeout,
            env={**os.environ, "PYTHONUNBUFFERED": "1"},
        )
        elapsed = time.perf_counter() - t0
        return {
            "case": case,
            "status": "PASS" if r.returncode == 0 else "FAIL",
            "returncode": r.returncode,
            "elapsed_s": round(elapsed, 2),
            "stdout": r.stdout[-4000:] if r.stdout else "",
            "stderr": r.stderr[-4000:] if r.stderr else "",
        }
    except subprocess.TimeoutExpired:
        return {"case": case, "status": "TIMEOUT", "returncode": -1,
                "elapsed_s": timeout, "stdout": "", "stderr": f"Timed out after {timeout}s"}
    except Exception:
        return {"case": case, "status": "ERROR", "returncode": -1,
                "elapsed_s": round(time.perf_counter() - t0, 2),
                "stdout": "", "stderr": traceback.format_exc()[-2000:]}


def main():
    parser = argparse.ArgumentParser(description="Run probe use cases")
    parser.add_argument("cases", nargs="*", help="Tags to match (e.g. 01 03); all if omitted")
    parser.add_argument("--only", nargs="*", help="Alias for positional cases")
    parser.add_argument("--loop", type=int, default=0, help="Re-run every N seconds")
    parser.add_argument("--timeout", type=int, default=600, help="Per-case timeout (s)")
    args = parser.parse_args()

    tags = args.cases or args.only or None
    cases = discover(tags)
    if not cases:
        print("No use cases found.")
        return 1

    os.makedirs(RESULTS_DIR, exist_ok=True)
    timestamp = datetime.now(timezone.utc).isoformat()
    iteration = 0

    while True:
        iteration += 1
        results = []
        for case in cases:
            print(f"\n{'#'*60}\n# {case}\n{'#'*60}\n")
            r = run_case(case, timeout=args.timeout)
            r["timestamp"] = timestamp
            print(f">>> {case}: {r['status']} ({r['elapsed_s']:.1f}s)")
            if r["status"] != "PASS" and r["stderr"]:
                for line in r["stderr"].strip().splitlines()[-5:]:
                    print(f"    {line}")
            with open(RUN_LOG, "a") as f:
                f.write(json.dumps(r) + "\n")
            results.append(r)

        n_pass = sum(1 for r in results if r["status"] == "PASS")
        print(f"\n{'='*60}")
        print(f"{'Case':>30s} {'Status':>8s} {'Time':>8s}")
        print(f"{'='*60}")
        for r in results:
            print(f"{r['case']:>30s} {r['status']:>8s} {r['elapsed_s']:>7.1f}s")
        print(f"{'='*60}")
        print(f"Total: {n_pass}/{len(results)} passed")

        if not args.loop:
            break
        print(f"\nSleeping {args.loop}s... (Ctrl+C to stop)")
        try:
            time.sleep(args.loop)
        except KeyboardInterrupt:
            break

    return sum(1 for r in results if r["status"] != "PASS")


if __name__ == "__main__":
    sys.exit(main())
