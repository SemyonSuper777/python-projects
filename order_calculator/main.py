def total(lines, customer, voucher, region):
    amount = sum(line["price"] * line["quantity"] for line in lines)
    if customer == "vip":
        amount *= 0.9
    elif customer == "employee":
        amount *= 0.8
    amount = max(0, amount - voucher)
    return round(amount + {"local": 5, "national": 15, "international": 40}[region], 2)

if __name__ == "__main__":
    print(total([{"price": 20, "quantity": 2}], "vip", 5, "local"))
