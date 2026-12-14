from decimal import Decimal

def calculate(weight, value, rate, fragile=False, insurance=False):
    if weight <= 0 or value < 0 or rate < 0:
        raise ValueError("Invalid shipment")
    return (rate + weight * Decimal("2.50") + (Decimal("3") if fragile else 0)
            + (value * Decimal("0.02") if insurance else 0)).quantize(Decimal("0.01"))

if __name__ == "__main__":
    print(calculate(Decimal("2"), Decimal("100"), Decimal("5")))
