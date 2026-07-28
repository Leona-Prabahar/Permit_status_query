"""Read-only SQL guard (backend copy).

Used as a final check on the SQL the model actually ran before it is surfaced to
the client. Mirrors the guard enforced inside the MCP server.
"""
from __future__ import annotations

import re

import sqlparse

FORBIDDEN_KEYWORDS = {
    "INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE", "TRUNCATE",
    "REPLACE", "GRANT", "REVOKE", "MERGE", "CALL", "EXEC", "EXECUTE",
    "LOCK", "UNLOCK", "RENAME", "SET", "USE", "ATTACH", "LOAD", "HANDLER",
    "PREPARE", "DEALLOCATE", "START", "COMMIT", "ROLLBACK", "SAVEPOINT",
    "INSTALL", "UNINSTALL", "SHUTDOWN", "KILL", "FLUSH", "RESET", "PURGE",
    "OPTIMIZE", "ANALYZE", "REPAIR", "CHECK", "CHANGE", "BACKUP", "RESTORE",
}

ALLOWED_STARTS = {"SELECT", "WITH"}

_TOKEN_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
_OUTFILE_RE = re.compile(r"\bINTO\s+(OUTFILE|DUMPFILE)\b", re.IGNORECASE)


class SQLGuardError(ValueError):
    """Raised when a query is not a permitted read-only statement."""


def sanitize_select(sql: str) -> str:
    if not sql or not sql.strip():
        raise SQLGuardError("Empty query.")

    cleaned = sqlparse.format(sql, strip_comments=True).strip()
    if not cleaned:
        raise SQLGuardError("Query contains no executable statement.")

    statements = [s for s in sqlparse.parse(cleaned)
                  if s.token_first(skip_cm=True) is not None]
    if len(statements) != 1:
        raise SQLGuardError("Only a single statement is permitted.")

    statement = statements[0]
    first_word = (statement.token_first(skip_cm=True).value or "").upper()
    if first_word not in ALLOWED_STARTS:
        raise SQLGuardError(
            f"Only read-only SELECT queries are permitted (statement starts with "
            f"'{first_word}')."
        )

    normalized = cleaned.rstrip().rstrip(";").strip()
    if ";" in normalized:
        raise SQLGuardError("Multiple statements are not permitted.")
    if _OUTFILE_RE.search(normalized):
        raise SQLGuardError("File export (INTO OUTFILE/DUMPFILE) is not permitted.")

    for token in _TOKEN_RE.findall(normalized.upper()):
        if token in FORBIDDEN_KEYWORDS:
            raise SQLGuardError(
                f"Forbidden keyword '{token}' detected — only read-only queries "
                f"are allowed."
            )

    return normalized
