"""Turn the evidence the tools returned into the answer contract.

Contract: order ID in; status, available quantity, shortage, evidence IDs and
data gaps out. Status is one of: at_risk, on_track, unknown, not_found, escalated.
"""

from __future__ import annotations

from northstar_agent import calc


def assess(order_id: str, evidence: dict[str, dict]) -> dict:
    answer = {
        "order_id": order_id,
        "status": "not_found",
        "qty": None,
        "available": None,
        "shortage": None,
        "evidence_ids": [],
        "data_gaps": [],
        "conflicts": [],
        "escalate": False,
        "escalation_reason": None,
    }
    order = evidence.get("get_order")
    if order is None or order["status"] != "ok":
        answer["data_gaps"].append(f"order {order_id} not found")
        return answer

    answer["qty"] = order["qty"]
    answer["evidence_ids"].append(order["source_id"])

    inventory = evidence["get_inventory"]
    answer["available"] = calc.available(inventory["on_hand"], inventory["allocated"])
    answer["shortage"] = calc.shortage(order["qty"], answer["available"])
    if inventory.get("source_id"):
        answer["evidence_ids"].append(inventory["source_id"])

    shipments = evidence.get("get_shipments", {}).get("shipments", [])
    answer["evidence_ids"].extend(item["record_id"] for item in shipments)
    answer["conflicts"].extend(_delivery_conflicts(shipments))

    answer["status"] = "at_risk" if answer["shortage"] > 0 or answer["conflicts"] else "on_track"
    if answer["conflicts"]:
        answer["escalate"] = True
        answer["escalation_reason"] = "delivery evidence conflicts"
    return answer


def _delivery_conflicts(shipments: list[dict]) -> list[str]:
    by_shipment: dict[str, list[dict]] = {}
    for item in shipments:
        by_shipment.setdefault(item["shipment_id"], []).append(item)
    conflicts = []
    for shipment_id, records in sorted(by_shipment.items()):
        views = {(record["status"], record["eta"]) for record in records}
        if len(views) > 1:
            described = "; ".join(
                f"{record['source']} says {record['status']}, ETA {record['eta']}"
                for record in records
            )
            conflicts.append(f"{shipment_id}: {described}")
    return conflicts
