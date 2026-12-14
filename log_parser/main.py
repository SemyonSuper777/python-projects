import sys

def parse(line):
    date, level, message = line.strip().split(" ", 2)
    return {"date": date, "level": level, "message": message}

if __name__ == "__main__":
    for line in sys.stdin:
        try:
            print(parse(line))
        except ValueError:
            print("Invalid line", file=sys.stderr)
