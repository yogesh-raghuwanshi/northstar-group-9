"""Fail if a credential is committed, or if .env is tracked by Git.

    uv run python scripts/secret_scan.py
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PATTERNS = {
    "AWS access key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "GitHub token": re.compile(r"\b(ghp|gho|ghs|ghu)_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}"),
    "OpenAI or Anthropic key": re.compile(r"\bsk-(ant-)?[A-Za-z0-9_-]{24,}"),
    "PyPI token": re.compile(r"pypi-[A-Za-z0-9_-]{40,}"),
    "Slack token": re.compile(r"xox[abpr]-[A-Za-z0-9-]{10,}"),
    "Private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
}


def tracked_files() -> list[Path]:
    done = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=False)
    if done.returncode != 0:
        return [path.relative_to(ROOT) for path in ROOT.rglob("*") if path.is_file()
                and ".git" not in path.parts and ".venv" not in path.parts]
    return [Path(line) for line in done.stdout.splitlines() if line]


def main() -> int:
    findings = []
    for relative in tracked_files():
        if relative.name == ".env" or relative.name.endswith(".env"):
            findings.append(f"{relative}: environment files must never be committed")
            continue
        path = ROOT / relative
        if not path.is_file() or path.stat().st_size > 1_000_000:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for label, pattern in PATTERNS.items():
            if pattern.search(text):
                findings.append(f"{relative}: looks like a {label}")
    for finding in findings:
        print(f"  {finding}")
    print("secret scan: " + ("FAIL" if findings else "clean"))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
