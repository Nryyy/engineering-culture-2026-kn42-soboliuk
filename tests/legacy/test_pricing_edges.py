import pytest

from legacy.pricing import calculate_order_total


def test_empty_order():
    assert calculate_order_total([], "regular", None, "local") == 0


@pytest.mark.parametrize(("price", "quantity"), [(-10, 1), (10, 0), (10, -1)])
def test_invalid_line_is_skipped(price, quantity):
    items = [{"price": 100, "quantity": 1}, {"price": price, "quantity": quantity}]
    assert calculate_order_total(items, "regular", None, "local") == 100


@pytest.mark.parametrize(("quantity", "expected"), [(1, 10), (9, 90), (10, 95), (11, 104.5)])
def test_bulk_discount(quantity, expected):
    items = [{"price": 10, "quantity": quantity}]
    assert calculate_order_total(items, "regular", None, "local") == expected


def test_bulk_discount_applies_per_line():
    items = [{"price": 10, "quantity": 10}, {"price": 10, "quantity": 2}]
    assert calculate_order_total(items, "regular", None, "local") == 115


@pytest.mark.parametrize(
    ("customer", "price", "expected"),
    [
        ("regular", 500, 500),
        ("regular", 501, 475.95),
        ("regular", 1000, 950),
        ("regular", 1001, 900.9),
        ("vip", 500, 500),
        ("vip", 501, 450.9),
        ("vip", 1000, 900),
        ("vip", 1001, 850.85),
        ("staff", 500, 500),
        ("staff", 501, 425.85),
        ("staff", 1000, 850),
        ("staff", 1001, 800.8),
        ("guest", 1200, 1200),
    ],
)
def test_customer_discount(customer, price, expected):
    items = [{"price": price, "quantity": 1}]
    assert calculate_order_total(items, customer, None, "local") == expected


@pytest.mark.parametrize(
    ("code", "price", "expected"),
    [("SPRING", 300, 300), ("SPRING", 301, 251), ("WELCOME", 100, 95), ("OTHER", 400, 400)],
)
def test_promo(code, price, expected):
    items = [{"price": price, "quantity": 1}]
    assert calculate_order_total(items, "regular", code, "local") == expected


@pytest.mark.parametrize(
    ("region", "price", "expected"),
    [
        ("national", 800, 860),
        ("national", 801, 801),
        ("international", 800, 950),
        ("international", 801, 901),
    ],
)
def test_delivery_threshold(region, price, expected):
    items = [{"price": price, "quantity": 1}]
    assert calculate_order_total(items, "guest", None, region) == expected


def test_delivery_uses_total_after_all_discounts():
    items = [{"price": 100, "quantity": 10}]
    # 950 після оптової знижки, 807.50 для staff, 757.50 після SPRING.
    assert calculate_order_total(items, "staff", "SPRING", "national") == 817.5
