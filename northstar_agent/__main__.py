"""Investigate one order from the terminal.

    uv run python -m northstar_agent ORD-2001
    uv run python -m northstar_agent ORD-2001 --max-steps 2
    uv run python -m northstar_agent ORD-2001 --fault get_inventory=slow
"""

from __future__ import annotations

import argparse
import json

from northstar_agent.supervisor import Limits, investigate


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m northstar_agent")
    parser.add_argument("order_id")
    parser.add_argument("--max-steps", type=int, default=Limits.max_steps)
    parser.add_argument("--max-ms", type=int, default=Limits.max_ms)
    parser.add_argument("--max-cost", type=float, default=Limits.max_cost_usd)
    parser.add_argument("--fault", action="append", default=[], help="tool=slow or tool=error")
    args = parser.parse_args(argv)
    faults = dict(item.split("=", 1) for item in args.fault)
    limits = Limits(max_steps=args.max_steps, max_ms=args.max_ms, max_cost_usd=args.max_cost)
    answer = investigate(args.order_id, limits=limits, faults=faults)
    print(json.dumps(answer, indent=2))
    print(f"\nReadable trace: uv run python -m northstar_agent.trace {answer['run']['trace']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
