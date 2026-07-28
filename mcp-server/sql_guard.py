"""Read-only SQL guard.

Guarantees that a query is a single, side-effect-free ``SELECT`` (or ``WITH ... SELECT``)
statement before it is ever sent to MySQL. This is the second of three layers of
defense (system prompt -> this guard -> SELECT-only DB user).
"""
from __future__ import annotations

import re

import sqlparse

# Any of these keywords appearing as a standalone token disqualifies the query.
FORBIDDEN_KEYWORDS = {
    "INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE", "TRUNCATE",
    "REPLACE", "GRANT", "REVOKE", "MERGE", "CALL", "EXEC", "EXECUTE",
    "LOCK", "UNLOCK", "RENAME", "SET", "USE", "ATTACH", "LOAD", "HANDLER",
    "PREPARE", "DEALLOCATE", "START", "COMMIT", "ROLLBACK", "SAVEPOINT",
    "INSTALL", "UNINSTALL", "SHUTDOWN", "KILL", "FLUSH", "RESET", "PURGE",
    "OPTIMIZE", "ANALYZE", "REPAIR", "CHECK", "CHANGE", "BACKUP", "RESTORE",
}

ALLOWED_STARTS = {"SELECT", "WITH"}

# Keyword regex (word boundaries, case-insensitive) built once.
_TOKEN_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
_OUTFILE_RE = re.compile(r"\bINTO\s+(OUTFILE|DUMPFILE)\b", re.IGNORECASE)
_LIMIT_RE = re.compile(r"\bLIMIT\b", re.IGNORECASE)


class SQLGuardError(ValueError):
    """Raised when a query is not a permitted read-only statement."""


def sanitize_select(sql: str) -> str:
    """Validate ``sql`` and return a cleaned, single-statement SELECT.

    Raises ``SQLGuardError`` for anything that is not read-only.
    """
    if not sql or not sql.strip():
        raise SQLGuardError("Empty query.")

    # Strip comments so a keyword can't hide inside `/* */` or `--`.
    cleaned = sqlparse.format(sql, strip_comments=True).strip()
    if not cleaned:
        raise SQLGuardError("Query contains no executable statement.")

    statements = [s for s in sqlparse.parse(cleaned)
                  if s.token_first(skip_cm=True) is not None]
    if len(statements) != 1:
        raise SQLGuardError("Only a single statement is permitted.")

    statement = statements[0]
    first_token = statement.token_first(skip_cm=True)
    first_word = (first_token.value or "").upper()
    if first_word not in ALLOWED_STARTS:
        raise SQLGuardError(
            f"Only read-only SELECT queries are permitted (statement starts with "
            f"'{first_word}')."
        )

    normalized = cleaned.rstrip().rstrip(";").strip()

    # Reject stacked statements (a semicolon anywhere but a trailing one).
    if ";" in normalized:
        raise SQLGuardError("Multiple statements are not permitted.")

    # Reject file exports.
    if _OUTFILE_RE.search(normalized):
        raise SQLGuardError("File export (INTO OUTFILE/DUMPFILE) is not permitted.")

    # Whole-token keyword scan.
    for token in _TOKEN_RE.findall(normalized.upper()):
        if token in FORBIDDEN_KEYWORDS:
            raise SQLGuardError(
                f"Forbidden keyword '{token}' detected — only read-only queries "
                f"are allowed."
            )

    return normalized


def enforce_limit(sql: str, max_rows: int) -> str:
    """Append a LIMIT clause if the query does not already have one."""
    if _LIMIT_RE.search(sql):
        return sql
    return f"{sql}\nLIMIT {int(max_rows)}"
