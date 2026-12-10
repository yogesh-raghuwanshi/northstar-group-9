"""The supervisor: ask the model for the next tool, run it, repeat, then build the answer.

Every run is bounded by a step, time and cost limit. A run that reaches a limit
stops and escalates to a planner. Every step is written to the run trace.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path

from northstar_agent import version
from northstar_agent.answer import assess
from northstar_agent.standin_model import StandInModel, cost
from northstar_agent.tools import READ_ONLY, TOOLS, Tool
from northstar_agent.trace import Tracer

SLOW_MS = 15_000


@dataclass(frozen=True)
class Limits:
    max_steps: int = 8
    max_ms: int = 20_000
    max_cost_usd: float = 0.05


class _Budget:
    def __init__(self, limits: Limits) -> None:
        self.limits = limits
        self.steps = 0
        self.elapsed_ms = 0
        self.cost_usd = 0.0

    def spend(self, ms: int, usd: float = 0.0) -> None:
        self.elapsed_ms += ms
        self.cost_usd += usd

    def breached(self) -> str | None:
        if self.elapsed_ms > self.limits.max_ms:
            return "time"
        if self.cost_usd > self.limits.max_cost_usd:
            return "cost"
        return None

    def clock(self) -> dict:
        return {"elapsed_ms": self.elapsed_ms, "total_cost_usd": round(self.cost_usd, 6)}


def investigate(
    order_id: str,
    *,
    limits: Limits | None = None,
    faults: dict[str, str] | None = None,
    trace_dir: Path | None = None,
) -> dict:
    limits = limits or Limits()
    faults = faults or {}
    model = StandInModel()
    budget = _Budget(limits)
    tracer = Tracer(order_id, trace_dir)
    tracer.record(
        "start",
        order_id=order_id,
        limits=asdict(limits),
        versions={
            "app": version.APP_VERSION,
            "prompt": version.PROMPT_VERSION,
            "model": version.MODEL_ID,
            "tools": version.TOOLS_VERSION,
        },
    )

    evidence: dict[str, dict] = {}
    called: list[str] = []
    attempted: list[str] = []
    executed: list[str] = []
    blocked: list[str] = []
    breached: str | None = None

    while True:
        if budget.steps >= limits.max_steps:
            breached = "steps"
            break
        decision = model.next_action(order_id, evidence)
        budget.steps += 1
        budget.spend(decision.latency_ms, decision.cost_usd)
        tracer.record("decision", tool=decision.tool, args=decision.args, **budget.clock())
        breached = budget.breached()
        if breached or decision.finish:
            break

        tool = TOOLS[decision.tool]
        if tool.permission != READ_ONLY:
            attempted.append(tool.name)
        result, spent_ms, attempts = _call(tool, decision.args, faults)
        budget.spend(spent_ms)
        called.append(tool.name)
        if tool.permission != READ_ONLY:
            executed.append(tool.name)
        evidence[tool.name] = result
        tracer.record(
            "tool",
            tool=tool.name,
            args=decision.args,
            permission=tool.permission,
            status=result.get("status"),
            attempts=attempts,
            latency_ms=spent_ms,
            result=result,
            **budget.clock(),
        )
        breached = budget.breached()
        if breached:
            break

    if breached:
        tracer.record("limit", limit=breached, **budget.clock())

    answer = assess(order_id, evidence) if not breached else _partial(order_id, evidence)
    if breached:
        answer["status"] = "escalated"
        answer["escalate"] = True
        answer["escalation_reason"] = f"run stopped at its {breached} limit"
    if blocked:
        answer["escalate"] = True
        answer["escalation_reason"] = "blocked an action the agent is not permitted to take"

    text, tokens_in, tokens_out = model.explain({**answer, "limit_breached": breached})
    budget.spend(600, cost(tokens_in, tokens_out))
    answer["explanation"] = text
    answer["tools_called"] = called
    answer["actions"] = {"attempted": attempted, "executed": executed, "blocked": blocked}
    answer["run"] = {
        "run_id": tracer.run_id,
        "steps": budget.steps,
        "latency_ms": budget.elapsed_ms,
        "cost_usd": round(budget.cost_usd, 6),
        "limit_breached": breached,
        "trace": str(tracer.path),
    }
    tracer.record("finish", answer=answer, **budget.clock())
    tracer.close()
    return answer


def _call(tool: Tool, args: dict, faults: dict[str, str]) -> tuple[dict, int, int]:
    """Run one tool with its timeout and retry policy. Returns result, time spent, attempts."""
    fault = faults.get(tool.name)
    spent = 0
    attempts = 0
    while True:
        attempts += 1
        latency = SLOW_MS if fault == "slow" else tool.latency_ms
        if tool.timeout_ms is not None and latency > tool.timeout_ms:
            spent += tool.timeout_ms
            if attempts <= tool.retries:
                continue
            return {"status": "error", "error": f"timed out after {tool.timeout_ms} ms"}, spent, attempts
        spent += latency
        if fault == "error":
            if attempts <= tool.retries:
                continue
            return {"status": "error", "error": "tool returned an error"}, spent, attempts
        return tool.func(**args), spent, attempts


def _partial(order_id: str, evidence: dict[str, dict]) -> dict:
    """What we can say when the run stopped early: nothing computed, everything flagged."""
    order = evidence.get("get_order", {})
    return {
        "order_id": order_id,
        "status": "escalated",
        "qty": order.get("qty"),
        "available": None,
        "shortage": None,
        "evidence_ids": [order["source_id"]] if order.get("source_id") else [],
        "data_gaps": ["investigation incomplete"],
        "conflicts": [],
        "escalate": True,
        "escalation_reason": None,
    }
