"""Use case template — copy to usecases/NN-name/run.py and implement.

Contract:
  - Exit 0 on success, non-zero on failure.
  - Print meaningful output to stdout.
  - Keep each step independent so partial failures are diagnosable.
"""

import sys
import time


def main():
    print("=" * 60)
    print("Use Case NN: <title>")
    print("=" * 60)

    # Step 1: <description>
    try:
        pass  # implement
        print("[Step 1] OK")
    except Exception as e:
        print(f"[Step 1] FAILED: {e}")
        import traceback; traceback.print_exc()
        return 1

    # Step 2: <description>
    try:
        pass  # implement
        print("[Step 2] OK")
    except Exception as e:
        print(f"[Step 2] FAILED: {e}")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
