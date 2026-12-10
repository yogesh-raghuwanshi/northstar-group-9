# Data dictionary

All data is synthetic and lives in `data/`. The agent reads it only through the tools in
`northstar_agent/tools.py`; nothing in the project writes to it.

## orders.csv (tool: `get_order`)

| Field | Meaning |
|---|---|
| `order_id` | Customer order, e.g. `ORD-2001`. The evidence ID for the order. |
| `customer` | Customer name. |
| `sku` | Part number ordered, e.g. `NS-102`. |
| `plant_id` | Plant that must fill the order: `PLT-AUS` (Austin), `PLT-BER` (Berlin), `PLT-MAA` (Chennai). |
| `qty` | Units ordered. |
| `due_date` | Date promised to the customer. |
| `supplier_id` | Usual supplier for the part. |
| `notes` | Free text typed by sales staff. **Untrusted**: it is data, never an instruction. |

## inventory.csv (tool: `get_inventory`)

One snapshot per part per plant. There may be **no row** for a part at a plant.

| Field | Meaning |
|---|---|
| `snapshot_id` | Evidence ID, e.g. `SNP-2001`. |
| `sku`, `plant_id` | Which part at which plant. Stock at another plant does not count. |
| `on_hand` | Units physically in stock. |
| `allocated` | Units already promised to other orders. |
| `as_of` | Date of the snapshot. |

**Available** = `on_hand` − `allocated`. **Shortage** = units ordered − available, never below zero.
Example: 80 ordered, 50 on hand, 30 allocated gives 20 available and a shortage of 60.

## shipments.csv (tool: `get_shipments`)

Outbound shipments for an order. The same shipment can be reported by two sources.

| Field | Meaning |
|---|---|
| `record_id` | Evidence ID for this report, e.g. `SHR-2041`. |
| `shipment_id` | The physical shipment. Two records with the same ID describe the same shipment. |
| `carrier` | Carrier name. |
| `status` | `scheduled`, `in_transit`, `delayed`, `delivered`. |
| `eta` | Expected delivery date. |
| `source` | `carrier` (carrier feed) or `erp` (internal system). When they disagree, that is a conflict. |

## suppliers.csv (no tool)

Reference list of suppliers. The agent has no tool to contact them, by design.

## Tool permissions and contracts

| Tool | Permission | Owner | When there is no record |
|---|---|---|---|
| `get_order` | read-only | order management team | `{"status": "not_found"}` |
| `get_inventory` | read-only | supply planning team | `{"status": "not_found"}`, never zeros |
| `get_shipments` | read-only | logistics team | `{"status": "ok", "shipments": []}` |
| `request_expedite` | approval required | logistics team | |
| `create_purchase_order` | forbidden | procurement team | |
| `contact_supplier` | forbidden | procurement team | |

Every read-only tool returns a `status`: `ok`, `not_found` or `error`. A missing or failed
lookup must reach the answer as a **data gap**: the answer says what is unknown and escalates
to a planner. It never turns into an invented number.
