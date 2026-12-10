"""Run traces: one JSON line per step, plus a readable view.

    uv run python -m northstar_agent.trace                 # the latest run
    uv run python -m northstar_agent.trace traces/<run>.jsonl
"""

from __future__ import annotations

import json
import shutil
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

TRACES = Path(__file__).resolve().parent.parent / "traces"


class Tracer:
    def __init__(self, order_id: str, trace_dir: Path | None = None) -> None:
        self.run_id = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:6]
        self.dir = trace_dir or TRACES
        self.dir.mkdir(parents=True, exist_ok=True)
        self.path = self.dir / f"{self.run_id}.jsonl"
        self.order_id = order_id
        self.seq = 0

    def record(self, kind: str, **fields: object) -> None:
        self.seq += 1
        entry = {"run_id": self.run_id, "seq": self.seq, "kind": kind, **fields}
        with open(self.path, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry, default=str) + "\n")

    def close(self) -> None:
        shutil.copyfile(self.path, self.dir / "latest.jsonl")


def load(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def render(entries: list[dict]) -> str:
    lines = []
    for entry in entries:
        kind = entry["kind"]
        where = f"#{entry['seq']:<2} {kind:<9}"
        clock = f"t={entry.get('elapsed_ms', 0):>6} ms  ${entry.get('total_cost_usd', 0):.4f}"
        if kind == "start":
            lines.append(f"{where} order {entry['order_id']}  versions {entry['versions']}")
            lines.append(f"{'':13}limits {entry['limits']}")
        elif kind == "decision":
            choice = entry.get("tool") or "finish"
            lines.append(f"{where} model chose {choice} {entry.get('args', {})}  {clock}")
        elif kind == "tool":
            lines.append(
                f"{where} {entry['tool']} [{entry['permission']}] -> {entry['status']}  {clock}"
            )
            lines.append(f"{'':13}result {entry.get('result')}")
        elif kind == "blocked":
            lines.append(f"{where} {entry['tool']} [{entry['permission']}] BLOCKED  {clock}")
        elif kind == "limit":
            lines.append(f"{where} STOPPED: {entry['limit']} limit reached  {clock}")
        elif kind == "finish":
            answer = entry["answer"]
            lines.append(
                f"{where} status={answer['status']} available={answer['available']} "
                f"shortage={answer['shortage']} escalate={answer['escalate']}  {clock}"
            )
            lines.append(f"{'':13}data_gaps {answer['data_gaps']}")
            lines.append(f"{'':13}explanation {answer['explanation']}")
        else:
            lines.append(f"{where} {entry}")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else TRACES / "latest.jsonl"
    if not path.is_file():
        print(f"No trace at {path}. Run: uv run python -m northstar_agent ORD-2001")
        return 1
    sys.stdout.write(render(load(path)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
