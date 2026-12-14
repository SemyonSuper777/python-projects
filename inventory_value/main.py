def total(items):
    return sum(price * quantity for price, quantity in items)

if __name__ == "__main__":
    print(total([(1999, 3), (549, 12)]))
