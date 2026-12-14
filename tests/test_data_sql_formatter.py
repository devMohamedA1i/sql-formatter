import json

from data_sql_formatter import extract_tables, format_sql, validate
from data_sql_formatter.cli import main

SQL = (
    "select u.id, u.name from users u join orders o on o.user_id = u.id "
    "where o.total > 100 group by u.id order by u.name limit 10"
)


def test_format_and_tables():
    formatted = format_sql(SQL)
    assert formatted.startswith("SELECT ")
    assert "FROM users u" in formatted
    assert "GROUP BY" in formatted
    assert extract_tables(SQL) == ["users", "orders"]


def test_validate_errors():
    assert validate("SELECT (1") == ["unbalanced parentheses"]
    assert validate(SQL) == []


def test_cli(tmp_path, capsys):
    query = tmp_path / "q.sql"
    query.write_text(SQL)
    assert main([str(query), "--extract-tables"]) == 0
    assert json.loads(capsys.readouterr().out) == ["users", "orders"]
    assert main([str(query)]) == 0
    assert "SELECT" in capsys.readouterr().out
