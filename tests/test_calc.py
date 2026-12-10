from northstar_agent import calc


def test_available_is_on_hand_minus_allocated():
    assert calc.available(50, 30) == 20


def test_shortage_is_what_stock_cannot_cover():
    assert calc.shortage(80, 20) == 60


def test_no_shortage_when_stock_covers_the_order():
    assert calc.shortage(40, 100) == 0
