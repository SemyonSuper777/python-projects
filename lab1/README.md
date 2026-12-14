# Personal library manager

Python 3.10+, standard library only. SQLite database is created automatically.

Run from this directory:

```sh
python main.py add-book "Dune" "Frank Herbert" --copies 2
python main.py add-reader Alice
python main.py catalog --query Dune
python main.py issue 1 1 --days 14
python main.py loans --overdue
python main.py return 1
python main.py loans --history
python main.py stats
python main.py export catalog.csv
```

IDs in the examples assume an empty database. Use `--db PATH` before a command to select another database. `library.py` implements persistence and business rules; `main.py` provides CLI and CSV export.
