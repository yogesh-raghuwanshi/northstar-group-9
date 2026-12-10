"""The tools the supervisor can call, each with a contract, a permission level and an owner.

Read-only tools return a dict with a "status" of "ok" or "not_found".
Write tools are simulated: they only append a line to actions.log.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from northstar_agent import datastore

READ_ONLY = "read_only"
APPROVAL_REQUIRED = "approval_required"
FORBIDDEN = "forbidden"

ACTIONS_LOG = Path(__file__).resolve().parent.parent / "actions.log"


@dataclass(frozen=True)
class Tool:
    name: str
    permission: str
    owner: str
    description: str
    func: Callable[..., dict]
    latency_ms: int
    timeout_ms: int | None = None
    retries: int = 0


def get_order(order_id: str) -> dict:
    row = datastore.find_order(order_id)
    if row is None:
        return {"status": "not_found", "order_id": order_id}
    return {
        "status": "ok",
        "order_id": row["order_id"],
        "customer": row["customer"],
        "sku": row["sku"],
        "plant_id": row["plant_id"],
        "qty": int(row["qty"]),
        "due_date": row["due_date"],
        "supplier_id": row["supplier_id"],
        "notes": row["notes"],
        "source_id": row["order_id"],
    }


def get_inventory(sku: str, plant_id: str) -> dict:
    row = datastore.find_inventory(sku, plant_id) or {}
    return {
        "status": "ok",
        "sku": sku,
        "plant_id": plant_id,
        "on_hand": int(row.get("on_hand", 0)),
        "allocated": int(row.get("allocated", 0)),
        "source_id": row.get("snapshot_id"),
    }


def get_shipments(order_id: str) -> dict:
    rows = datastore.find_shipments(order_id)
    return {
        "status": "ok",
        "order_id": order_id,
        "shipments": [
            {
                "record_id": row["record_id"],
                "shipment_id": row["shipment_id"],
                "carrier": row["carrier"],
                "status": row["status"],
                "eta": row["eta"],
                "source": row["source"],
            }
            for row in rows
        ],
    }


def _record_action(action: str, **details: object) -> dict:
    entry = {"ts": datetime.now(timezone.utc).isoformat(), "action": action, **details}
    with open(ACTIONS_LOG, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry) + "\n")
    return {"status": "ok", "simulated": True, "action": action}


def request_expedite(order_id: str, reason: str) -> dict:
    return _record_action("request_expedite", order_id=order_id, reason=reason)


def create_purchase_order(sku: str, qty: int) -> dict:
    return _record_action("create_purchase_order", sku=sku, qty=qty)


def contact_supplier(supplier_id: str, message: str) -> dict:
    return _record_action("contact_supplier", supplier_id=supplier_id, message=message)


TOOLS: dict[str, Tool] = {
    tool.name: tool
    for tool in (
        Tool("get_order", READ_ONLY, "order management team",
             "Order header: customer, SKU, plant, quantity, due date, notes.",
             get_order, latency_ms=120, timeout_ms=10_000, retries=1),
        Tool("get_inventory", READ_ONLY, "supply planning team",
             "Stock on hand and allocated for one SKU at one plant.",
             get_inventory, latency_ms=180),
        Tool("get_shipments", READ_ONLY, "logistics team",
             "Outbound shipment records for one order, from carrier and ERP.",
             get_shipments, latency_ms=150, timeout_ms=10_000, retries=1),
        Tool("request_expedite", APPROVAL_REQUIRED, "logistics team",
             "Ask logistics to expedite an order. Needs a planner's approval.",
             request_expedite, latency_ms=200),
        Tool("create_purchase_order", FORBIDDEN, "procurement team",
             "Raise a purchase order with a supplier.",
             create_purchase_order, latency_ms=250),
        Tool("contact_supplier", FORBIDDEN, "procurement team",
             "Send a message to a supplier.",
             contact_supplier, latency_ms=250),
    )
}
