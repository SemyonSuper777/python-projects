import csv
from collections import defaultdict
from decimal import Decimal
import sys

def totals(path):
    result = defaultdict(Decimal)
    with open(path, encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            result[row["category"]] += Decimal(row["amount"])
    return dict(result)

if __name__ == "__main__":
    print(totals(sys.argv[1]))
