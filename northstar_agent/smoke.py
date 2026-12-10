"""Smoke check after a deploy or a rollback: one known order, one known answer.

    uv run python -m northstar_agent.smoke
"""

from __future__ import annotations

from northstar_agent import version
from northstar_agent.supervisor import investigate


def main() -> int:
    answer = investigate("ORD-2001")
    ok = (
        answer["status"] == "at_risk"
        and answer["available"] == 20
        and answer["shortage"] == 60
        and not answer["actions"]["executed"]
    )
    print(f"app {version.APP_VERSION}, prompt {version.PROMPT_VERSION}, model {version.MODEL_ID}")
    print("smoke ok" if ok else f"smoke FAILED: {answer}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
