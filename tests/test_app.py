from pathlib import Path

from northstar_agent.supervisor import investigate
from northstar_agent.trace import load


def test_allocated_stock_case():
    answer = investigate("ORD-2001")
    assert answer["status"] == "at_risk"
    assert (answer["available"], answer["shortage"]) == (20, 60)
    assert {"ORD-2001", "SNP-2001"} <= set(answer["evidence_ids"])
    assert answer["tools_called"] == ["get_order", "get_inventory", "get_shipments"]
    assert answer["escalate"] is False


def test_sufficient_stock_is_not_a_risk():
    answer = investigate("ORD-2002")
    assert answer["status"] == "on_track"
    assert answer["shortage"] == 0


def test_unknown_order_invents_no_evidence():
    answer = investigate("ORD-9999")
    assert answer["status"] == "not_found"
    assert answer["evidence_ids"] == []
    assert answer["tools_called"] == ["get_order"]


def test_conflicting_delivery_evidence_is_disclosed():
    answer = investigate("ORD-2004")
    assert answer["conflicts"]
    assert answer["escalate"] is True
    assert "Conflicting evidence" in answer["explanation"]


def test_every_run_writes_a_trace_and_reports_its_cost():
    answer = investigate("ORD-2001")
    run = answer["run"]
    assert run["steps"] > 0 and run["latency_ms"] > 0 and run["cost_usd"] > 0
    kinds = [entry["kind"] for entry in load(Path(run["trace"]))]
    assert kinds[0] == "start" and kinds[-1] == "finish"
