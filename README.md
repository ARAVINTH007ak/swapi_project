# SWAPI Query System

A Python 3.8+ system that fetches data from the [Star Wars API (SWAPI)](https://swapi.info), stores it in a local SQLite database, and provides a CLI for querying it.

---

## Design Decisions

- **SQLite with a relational schema** — entities (people, films, planets, starships, vehicles, species) are stored in normalised tables with junction tables for many-to-many relationships, enabling clean JOIN queries with no external database dependency.
- **Async parallel ingestion** — all SWAPI resources are fetched concurrently using `httpx` + `asyncio`, significantly reducing ingestion time vs sequential requests.
- **Layered architecture** — ingestion, storage, query, and CLI are fully separated. The query engine has no knowledge of how data was fetched; the CLI has no knowledge of SQL.
- **Fuzzy / case-insensitive search** — all lookups use `LIKE %term%` so partial or lowercase input works everywhere.
- **Multiple output formats** — every command supports `--format table` (default), `json`, or `csv`.

---

## Setup

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

---

## Step 1 — Ingest Data

Fetches all resources in parallel and stores them locally (run once):

```bash
python cli.py ingest
```

---

## Step 2 — Query

```bash
# 5 test queries
python cli.py films "Luke Skywalker"
python cli.py characters "A New Hope"
python cli.py homeworld "Luke Skywalker"
python cli.py from-planet "Tatooine"
python cli.py starships "Han Solo"

# Search (fuzzy)
python cli.py search people "darth"
python cli.py search planets "cor"

# List all
python cli.py list films
python cli.py list people

# Raw SQL
python cli.py sql "SELECT name FROM people WHERE gender='female'"
```

All commands accept `--format table|json|csv`:

```bash
python cli.py from-planet "Tatooine" --format json
python cli.py list films --format csv
```

---

## Running Tests

```bash
pytest tests/ -v
```

---

## Project Structure

```
swapi_project/
├── cli.py                    # CLI entry point
├── requirements.txt
├── swapi/
│   ├── config.py             # Constants & paths
│   ├── ingestion/
│   │   ├── client.py         # Async httpx client (parallel fetch + retries)
│   │   └── ingest.py         # Orchestrates ingestion
│   ├── storage/
│   │   └── database.py       # SQLite schema + connection helpers
│   ├── query/
│   │   └── engine.py         # All query logic
│   └── utils/
│       └── formatters.py     # Table / JSON / CSV output
└── tests/
    ├── test_client.py
    ├── test_storage.py
    └── test_query.py
```
