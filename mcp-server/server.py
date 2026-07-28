"""MCP server exposing the county permits MySQL database as read-only tools.

Transport: Streamable HTTP (so the FastAPI backend can reach it over the Docker
network). The server offers four tools — get_schema, list_tables, describe_table
and run_select_query — all of which are strictly read-only.
"""
from __future__ import annotations

import datetime
import decimal
import os
from contextlib import contextmanager
from typing import Any

import pymysql
from pymysql.cursors import DictCursor

from mcp.server.fastmcp import FastMCP

from sql_guard import SQLGuardError, enforce_limit, sanitize_select

# --------------------------------------------------------------------------- #
# Configuration (all via environment)
# --------------------------------------------------------------------------- #
DB_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "db"),
    "port": int(os.getenv("MYSQL_PORT", "3306")),
    "user": os.getenv("MYSQL_USER", "permit_reader"),
    "password": os.getenv("MYSQL_PASSWORD", ""),
    "database": os.getenv("MYSQL_DATABASE", "permits"),
    "charset": "utf8mb4",
    "cursorclass": DictCursor,
    "connect_timeout": 10,
    "read_timeout": 30,
}

MAX_ROWS = int(os.getenv("MAX_ROWS", "200"))

mcp = FastMCP(
    "permit-mysql",
    instructions=(
        "Read-only access to the county building-permits database. "
        "Use run_select_query to answer questions; it only accepts SELECT statements."
    ),
    host=os.getenv("MCP_HOST", "0.0.0.0"),
    port=int(os.getenv("MCP_PORT", "8001")),
)


# --------------------------------------------------------------------------- #
# Database helpers
# --------------------------------------------------------------------------- #
@contextmanager
def get_connection():
    conn = pymysql.connect(**DB_CONFIG)
    try:
        yield conn
    finally:
        conn.close()


def _json_safe(value: Any) -> Any:
    """Convert MySQL/Python types the JSON encoder can't handle."""
    if isinstance(value, decimal.Decimal):
        return float(value)
    if isinstance(value, (datetime.date, datetime.datetime)):
        return value.isoformat()
    if isinstance(value, datetime.timedelta):
        return str(value)
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return value


def _clean_rows(rows: list[dict]) -> list[dict]:
    return [{k: _json_safe(v) for k, v in row.items()} for row in rows]


# --------------------------------------------------------------------------- #
# Tools
# --------------------------------------------------------------------------- #
@mcp.tool()
def list_tables() -> dict:
    """List the tables available in the permits database."""
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute("SHOW TABLES")
        tables = [list(row.values())[0] for row in cur.fetchall()]
    return {"tables": tables}


@mcp.tool()
def describe_table(table_name: str) -> dict:
    """Describe the columns of a table (name, type, nullability, key).

    Only tables in the current database can be described.
    """
    # Validate identifier — letters, digits, underscore only.
    if not table_name or not table_name.replace("_", "").isalnum():
        return {"error": "Invalid table name."}
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT COLUMN_NAME AS name, COLUMN_TYPE AS type,
                   IS_NULLABLE AS nullable, COLUMN_KEY AS `key`,
                   COLUMN_DEFAULT AS `default`
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = %s
            ORDER BY ORDINAL_POSITION
            """,
            (table_name,),
        )
        columns = _clean_rows(cur.fetchall())
    if not columns:
        return {"error": f"Table '{table_name}' not found."}
    return {"table": table_name, "columns": columns}


@mcp.tool()
def get_schema() -> dict:
    """Return a compact text description of every table and column.

    Intended to be embedded in the model's system prompt so it can write correct
    SQL without extra round-trips.
    """
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT TABLE_NAME AS t, COLUMN_NAME AS c, COLUMN_TYPE AS ty,
                   IS_NULLABLE AS n
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE()
            ORDER BY TABLE_NAME, ORDINAL_POSITION
            """
        )
        rows = cur.fetchall()

    tables: dict[str, list[str]] = {}
    for r in rows:
        null_flag = "" if r["n"] == "YES" else " NOT NULL"
        tables.setdefault(r["t"], []).append(f"  {r['c']} {r['ty']}{null_flag}")

    lines = []
    for table, cols in tables.items():
        lines.append(f"TABLE {table} (")
        lines.append(",\n".join(cols))
        lines.append(")")
    return {"schema": "\n".join(lines)}


@mcp.tool()
def run_select_query(sql: str) -> dict:
    """Execute a read-only SELECT query and return the rows.

    The query MUST be a single SELECT (or WITH ... SELECT) statement. Any write
    or DDL statement is rejected. A LIMIT is applied automatically if absent.
    Returns: {sql, columns, rows, row_count} or {error}.
    """
    try:
        safe_sql = sanitize_select(sql)
    except SQLGuardError as exc:
        return {"error": str(exc)}

    safe_sql = enforce_limit(safe_sql, MAX_ROWS)

    try:
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute(safe_sql)
            rows = _clean_rows(cur.fetchall())
            columns = [d[0] for d in cur.description] if cur.description else []
    except pymysql.MySQLError as exc:
        # e.g. syntax error, or the read-only user rejecting a write.
        return {"error": f"Database error: {exc}"}

    return {
        "sql": safe_sql,
        "columns": columns,
        "rows": rows,
        "row_count": len(rows),
    }


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
