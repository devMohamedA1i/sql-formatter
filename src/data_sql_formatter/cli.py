"""CLI for data-sql-formatter."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import extract_tables, format_sql, tokenize, validate


def build_parser():
    p = argparse.ArgumentParser(
        prog="data-sql-formatter", description="Format SQL and extract table references."
    )
    p.add_argument("sql", nargs="?", default="-", help="SQL file, or - (stdin)")
    p.add_argument("--extract-tables", action="store_true")
    p.add_argument("--tokens", action="store_true", help="dump tokens as JSON")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        text = sys.stdin.read() if args.sql == "-" else Path(args.sql).read_text(encoding="utf-8")
        errors = validate(text)
        if errors:
            print(f"error: {'; '.join(errors)}", file=sys.stderr)
            return 1
        if args.tokens:
            print(json.dumps(tokenize(text), indent=2))
        elif args.extract_tables:
            print(json.dumps(extract_tables(text), indent=2))
        else:
            sys.stdout.write(format_sql(text))
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
