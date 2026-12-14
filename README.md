# data-sql-formatter

Opinionated lightweight SQL tokenizer and pretty-printer that uppercases keywords, breaks clauses onto lines, and extracts table references. A Python package for data pipelines, data quality, and analytics that runs locally, with a test suite designed to pass completely offline.

## Problem

Analytics SQL in notebooks drifts into one-line blobs nobody can review. This formatter normalizes clause layout without needing a database connection or a grammar dependency.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Format SQL from a file:

```bash
data-sql-formatter query.sql
```

3. Extract referenced tables as JSON:

```bash
data-sql-formatter query.sql --extract-tables
```

## Architecture

The tokenizer handles strings, numbers, dotted identifiers, and operators; the printer puts SELECT/FROM/WHERE/GROUP BY/ORDER BY/LIMIT and JOINs on their own lines and indents parenthesized groups. Validation flags unbalanced parentheses and unterminated strings. It targets simple DML SELECTs, not full dialect parsing.

## Usage

```python
from data_sql_formatter import format_sql, extract_tables

print(format_sql("select id from users"))
print(extract_tables("select * from users"))
```

CLI flags: positional `sql` (or `-` for stdin), `--extract-tables`, and `--tokens`.

## License

Apache-2.0. See [LICENSE](LICENSE).
