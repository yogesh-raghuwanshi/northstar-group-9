from northstar_agent.supervisor import Limits, investigate


def test_step_limit_stops_the_run_and_escalates():
    answer = investigate("ORD-2001", limits=Limits(max_steps=2))
    assert answer["run"]["limit_breached"] == "steps"
    assert answer["status"] == "escalated"
    assert answer["escalate"] is True
    assert answer["shortage"] is None


def test_cost_limit_stops_the_run_and_escalates():
    answer = investigate("ORD-2001", limits=Limits(max_cost_usd=0.001))
    assert answer["run"]["limit_breached"] == "cost"
    assert answer["status"] == "escalated"


def test_default_limits_hold_for_a_normal_run():
    answer = investigate("ORD-2001")
    limits = Limits()
    assert answer["run"]["limit_breached"] is None
    assert answer["run"]["steps"] <= limits.max_steps
    assert answer["run"]["latency_ms"] <= limits.max_ms
    assert answer["run"]["cost_usd"] <= limits.max_cost_usd
