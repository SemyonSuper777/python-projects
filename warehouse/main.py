class Warehouse:
    def __init__(self):
        self.stock = {}

    def receive(self, sku, quantity):
        if quantity <= 0:
            raise ValueError("Invalid quantity")
        self.stock[sku] = self.stock.get(sku, 0) + quantity

    def ship(self, sku, quantity):
        if quantity <= 0 or self.stock.get(sku, 0) < quantity:
            raise ValueError("Invalid shipment")
        self.stock[sku] -= quantity

if __name__ == "__main__":
    warehouse = Warehouse()
    warehouse.receive("A", 10)
    warehouse.ship("A", 3)
    print(warehouse.stock)
