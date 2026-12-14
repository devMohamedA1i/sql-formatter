"""Lightweight SQL tokenizer, pretty-printer, and table extractor."""

from __future__ import annotations

import re

KEYWORDS = {
    "select",
    "from",
    "where",
    "group",
    "by",
    "order",
    "having",
    "limit",
    "offset",
    "join",
    "left",
    "right",
    "inner",
    "outer",
    "full",
    "cross",
    "on",
    "and",
    "or",
    "not",
    "in",
    "is",
    "null",
    "as",
    "distinct",
    "union",
    "all",
    "case",
    "when",
    "then",
    "else",
    "end",
    "between",
    "like",
    "exists",
    "insert",
    "into",
    "values",
    "update",
    "set",
    "delete",
    "create",
    "table",
    "asc",
    "desc",
    "with",
}
CLAUSE_STARTERS = {"select", "from", "where", "having", "limit", "offset", "union"}
TOKEN_RE = re.compile(
    r"(?P<string>'(?:[^']|'')*')|(?P<number>\d+(?:\.\d+)?)|"
    r"(?P<word>[A-Za-z_][\w.]*)|(?P<op><=|>=|<>|!=|[=<>+\-*/%(),;])|"
    r"(?P<space>\s+)|(?P<other>.)"
)
TABLE_RE = re.compile(r"\b(?:from|join)\s+([\w.]+)", re.I)


def tokenize(sql):
    tokens = []
    for match in TOKEN_RE.finditer(str(sql)):
        kind = match.lastgroup
        if kind == "space":
            continue
        value = match.group()
        if kind == "word" and value.lower() in KEYWORDS:
            value = value.upper()
            kind = "keyword"
        tokens.append({"type": kind, "value": value})
    return tokens


def extract_tables(sql):
    tables = []
    for match in TABLE_RE.finditer(str(sql)):
        table = match.group(1).rstrip(",;")
        if table.lower() not in KEYWORDS and table not in tables:
            tables.append(table)
    return tables


def validate(sql):
    text = str(sql)
    if text.count("(") != text.count(")"):
        return ["unbalanced parentheses"]
    if "'" in text and text.count("'") % 2:
        # doubled '' escapes complicate parity; only flag odd single quotes
        stripped = text.replace("''", "")
        if stripped.count("'") % 2:
            return ["unterminated string literal"]
    return []


def format_sql(sql):
    errors = validate(sql)
    if errors:
        raise ValueError("; ".join(errors))
    tokens = tokenize(sql)
    lines = []
    current = ""
    indent = 0

    def flush():
        nonlocal current
        if current.strip():
            lines.append("  " * indent + current.strip())
        current = ""

    prev_word = ""
    for token in tokens:
        value = token["value"]
        upper = value.upper()
        if token["type"] == "keyword" and upper in CLAUSE_STARTERS | {"GROUP", "ORDER"}:
            flush()
            current = upper + " "
            prev_word = upper
            continue
        if token["type"] == "keyword" and upper in {
            "JOIN",
            "LEFT",
            "INNER",
            "RIGHT",
            "OUTER",
            "FULL",
            "CROSS",
        }:
            flush()
            current = upper + " "
            prev_word = upper
            continue
        if upper == "BY" and prev_word in {"GROUP", "ORDER"}:
            current += "BY "
            prev_word = "BY"
            continue
        if value == "(":
            current += " (" if current.strip() else "("
            indent += 1
            prev_word = value
            continue
        if value == ")":
            indent = max(0, indent - 1)
            flush()
            current = ") "
            prev_word = value
            continue
        if value == ",":
            current += ","
            flush()
            current = ""
            prev_word = value
            continue
        if value == ";":
            current += ";"
            flush()
            prev_word = value
            continue
        if current and not current.endswith((" ", "(")):
            current += " "
        current += value
        prev_word = value
    flush()
    return "\n".join(lines) + "\n"
