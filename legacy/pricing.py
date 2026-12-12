"""Розрахунок вартості замовлення зі знижками та доставкою."""

BULK_QUANTITY = 10
BULK_RATE = 0.05
HIGH_THRESHOLD = 1000
LOW_THRESHOLD = 500
HIGH_RATES = {"regular": 0.10, "vip": 0.15, "staff": 0.20}
LOW_RATES = {"regular": 0.05, "vip": 0.10, "staff": 0.15}
WELCOME_RATE = 0.05
SPRING_THRESHOLD = 300
SPRING_DISCOUNT = 50
DELIVERY_THRESHOLD = 800
NATIONAL_FEE = 60
INTERNATIONAL_FEE = 150
REDUCED_INTERNATIONAL_FEE = 100


def _subtotal(items):
    total = 0
    for item in items:
        quantity = item["quantity"]
        if not (quantity > 0 and item["price"] > 0):
            continue
        line = item["price"] * quantity
        if quantity >= BULK_QUANTITY:
            line -= line * BULK_RATE
        total += line
    return total


def _apply_customer_discount(total, customer_type):
    if total <= LOW_THRESHOLD:
        return total
    rates = HIGH_RATES if total > HIGH_THRESHOLD else LOW_RATES
    if not isinstance(customer_type, str) or customer_type not in rates:
        return total
    return total - total * rates[customer_type]


def _apply_promo(total, promo_code):
    if promo_code == "WELCOME":
        return total - total * WELCOME_RATE
    if promo_code == "SPRING" and total > SPRING_THRESHOLD:
        return total - SPRING_DISCOUNT
    return total


def _delivery_fee(total, region):
    if region == "local":
        return 0
    if region == "national":
        return 0 if total > DELIVERY_THRESHOLD else NATIONAL_FEE
    return REDUCED_INTERNATIONAL_FEE if total > DELIVERY_THRESHOLD else INTERNATIONAL_FEE


def calculate_order_total(items, customer_type, promo_code, region):
    total = _subtotal(items)
    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo(total, promo_code)
    total += _delivery_fee(total, region)
    return round(max(total, 0), 2)
