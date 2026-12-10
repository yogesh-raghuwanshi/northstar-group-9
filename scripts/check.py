"""The required checks. CI runs exactly this, so a local pass predicts a CI pass.

    uv run python scripts/check.py
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CHECKS = [
    ("tests", [sys.executable, "-m", "pytest", "-q"]),
    ("lint", [sys.executable, "-m", "ruff", "check", "."]),
    ("secrets", [sys.executable, "scripts/secret_scan.py"]),
]


def main() -> int:
    results = []
    for name, command in CHECKS:
        print(f"\n== {name}: {' '.join(command[1:])}", flush=True)
        done = subprocess.run(command, cwd=ROOT, check=False)
        results.append((name, done.returncode == 0))
    audit = shutil.which("pip-audit")
    if audit:
        print("\n== dependencies: pip-audit", flush=True)
        done = subprocess.run([audit, "--progress-spinner", "off"], cwd=ROOT, check=False)
        results.append(("dependencies", done.returncode == 0))
    else:
        print("\n== dependencies: skipped (pip-audit is not installed here; CI or triage can run it)")
    print("\nSummary")
    for name, ok in results:
        print(f"  {'PASS' if ok else 'FAIL'}  {name}")
    return 0 if all(ok for _, ok in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
