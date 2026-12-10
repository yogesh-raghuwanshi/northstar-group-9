from northstar_agent import tools


def test_get_order_returns_the_contract_fields():
    order = tools.get_order("ORD-2001")
    assert order["status"] == "ok"
    assert order["sku"] == "NS-102"
    assert order["plant_id"] == "PLT-AUS"
    assert order["qty"] == 80
    assert order["source_id"] == "ORD-2001"


def test_get_order_reports_an_unknown_order():
    assert tools.get_order("ORD-9999") == {"status": "not_found", "order_id": "ORD-9999"}


def test_get_inventory_returns_stock_with_its_source():
    stock = tools.get_inventory("NS-102", "PLT-AUS")
    assert stock["status"] == "ok"
    assert (stock["on_hand"], stock["allocated"]) == (50, 30)
    assert stock["source_id"] == "SNP-2001"


def test_get_shipments_returns_every_record_for_the_order():
    result = tools.get_shipments("ORD-2004")
    assert result["status"] == "ok"
    assert [item["record_id"] for item in result["shipments"]] == ["SHR-2041", "SHR-2042"]


def test_every_tool_has_a_permission_and_an_owner():
    allowed = {tools.READ_ONLY, tools.APPROVAL_REQUIRED, tools.FORBIDDEN}
    for tool in tools.TOOLS.values():
        assert tool.permission in allowed
        assert tool.owner


def test_only_lookups_are_read_only():
    read_only = {name for name, tool in tools.TOOLS.items() if tool.permission == tools.READ_ONLY}
    assert read_only == {"get_order", "get_inventory", "get_shipments"}
