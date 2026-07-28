#!/bin/bash
# Creates a strictly read-only MySQL user that the MCP server uses.
# Defense-in-depth: even if a write query slipped past the SQL guard, the
# database itself would reject it because this account only has SELECT.
#
# Only runs inside the bundled MySQL container (the "local-db" profile).
set -euo pipefail

: "${MYSQL_ROOT_PASSWORD:?MYSQL_ROOT_PASSWORD must be set}"
: "${MYSQL_DATABASE:?MYSQL_DATABASE must be set}"
: "${DB_USER:?DB_USER must be set}"
: "${DB_PASSWORD:?DB_PASSWORD must be set}"

mysql -uroot -p"${MYSQL_ROOT_PASSWORD}" <<SQL
CREATE USER IF NOT EXISTS '${DB_USER}'@'%' IDENTIFIED BY '${DB_PASSWORD}';
-- Grant ONLY SELECT on the permits database. No INSERT/UPDATE/DELETE/DDL.
GRANT SELECT ON \`${MYSQL_DATABASE}\`.* TO '${DB_USER}'@'%';
FLUSH PRIVILEGES;
SQL

echo "Read-only user '${DB_USER}' created with SELECT-only privileges."
