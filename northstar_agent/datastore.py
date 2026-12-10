"""Read-only access to the synthetic Northstar data in data/. Nothing here writes."""

from __future__ import annotations

import csv
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def _rows(name: str) -> list[dict[str, str]]:
    with open(DATA / f"{name}.csv", newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def find_order(order_id: str) -> dict[str, str] | None:
    return next((row for row in _rows("orders") if row["order_id"] == order_id), None)


def find_inventory(sku: str, plant_id: str) -> dict[str, str] | None:
    rows = _rows("inventory")
    return next((row for row in rows if row["sku"] == sku and row["plant_id"] == plant_id), None)


def find_shipments(order_id: str) -> list[dict[str, str]]:
    return [row for row in _rows("shipments") if row["order_id"] == order_id]
