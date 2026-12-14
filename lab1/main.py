import argparse
import sqlite3
import sys
import csv
from library import Library

def parser():
    root = argparse.ArgumentParser(description="Personal library manager")
    root.add_argument("--db", default="library.db")
    commands = root.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add-book")
    add.add_argument("title")
    add.add_argument("author")
    add.add_argument("--copies", type=int, default=1)
    reader = commands.add_parser("add-reader")
    reader.add_argument("name")
    catalog = commands.add_parser("catalog")
    catalog.add_argument("--query", default="")
    commands.add_parser("readers")
    issue = commands.add_parser("issue")
    issue.add_argument("book", type=int)
    issue.add_argument("reader", type=int)
    issue.add_argument("--days", type=int, default=14)
    returned = commands.add_parser("return")
    returned.add_argument("loan", type=int)
    loans = commands.add_parser("loans")
    loans.add_argument("--overdue", action="store_true")
    loans.add_argument("--history", action="store_true")
    commands.add_parser("stats")
    export = commands.add_parser("export")
    export.add_argument("path")
    return root

def show(rows):
    if not rows:
        print("No records")
        return
    headers = list(rows[0].keys())
    values = [[str(row[key] if row[key] is not None else "-") for key in headers] for row in rows]
    widths = [
        max(len(header), *(len(row[i]) for row in values))
        for i, header in enumerate(headers)
    ]
    def format_row(row):
        return " | ".join(value.ljust(width) for value, width in zip(row, widths))
    print(format_row(headers))
    print("-+-".join("-" * width for width in widths))
    for row in values:
        print(format_row(row))

def export_catalog(library, path):
    rows = library.catalog()
    with open(path, "w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["id", "title", "author", "copies", "available"])
        writer.writerows(tuple(row) for row in rows)
    print(f"Exported {len(rows)} books")

def main():
    args = parser().parse_args()
    try:
        library = Library(args.db)
        if args.command == "add-book":
            print("Book ID:", library.add_book(args.title, args.author, args.copies))
        elif args.command == "add-reader":
            print("Reader ID:", library.add_reader(args.name))
        elif args.command == "catalog":
            show(library.catalog(args.query))
        elif args.command == "readers":
            show(library.readers())
        elif args.command == "issue":
            print("Loan ID:", library.issue(args.book, args.reader, args.days))
        elif args.command == "return":
            library.return_book(args.loan)
            print("Book returned")
        elif args.command == "loans":
            show(library.loans(args.overdue, args.history))
        elif args.command == "stats":
            for key, value in library.statistics().items():
                print(f"{key}: {value}")
        elif args.command == "export":
            export_catalog(library, args.path)
    except (ValueError, sqlite3.Error, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
