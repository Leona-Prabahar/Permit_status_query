# Permit Status Query

A production-ready, full-stack application that lets county permit-office counter
staff ask questions about building permits **in plain English** — e.g.
_"How many electrical permits are still pending from June?"_ — and get an answer,
the exact SQL that produced it, and a results table. The assistant is strictly
**read-only**: it translates questions into `SELECT` queries and refuses anything
that would change data.

---

## Architecture

```
┌────────────┐   HTTP/JSON   ┌───────────────┐   MCP (Streamable HTTP)   ┌──────────────┐   SQL (SELECT only)   ┌─────────┐
│  Frontend  │ ────────────▶ │    Backend    │ ────────────────────────▶ │  MCP Server  │ ────────────────────▶ │  MySQL  │
│ React + TS │               │    FastAPI    │                           │  (read-only) │   (read-only user)    │   8.0   │
│  (nginx)   │ ◀──────────── │  + Anthropic  │ ◀──────────────────────── │   MySQL      │ ◀──────────────────── │         │
└────────────┘   sql+rows    └───────────────┘   tool results            └──────────────┘   rows                 └─────────┘
```

- **Frontend** (`frontend/`) — React + TypeScript + Vite + Tailwind. A chat-style
  question box, an answers panel, and a results table. It talks **only** to the
  backend; it never sees the database or the Anthropic API.
- **Backend** (`backend/`) — FastAPI. It orchestrates everything: connects to the
  MCP server, runs the Anthropic tool-use loop, captures the generated SQL, and
  returns the SQL + rows + a plain-English explanation.
- **MCP server** (`mcp-server/`) — a Model Context Protocol server (Streamable
  HTTP) exposing four read-only tools over MySQL: `get_schema`, `list_tables`,
  `describe_table`, and `run_select_query`.
- **Database** (`database/`) — MySQL 8 with a seeded `permits` table and a
  provisioned **SELECT-only** user.

### Request flow

1. The frontend `POST`s `{ "question": "..." }` to `/api/query`.
2. The backend fetches the schema from the MCP server and prompts Claude
   (`claude-sonnet-5`) with the read-only tools.
3. Claude writes a `SELECT` and calls `run_select_query`; the backend routes that
   call to the MCP server, which validates and executes it.
4. The backend returns the SQL, the result rows, and Claude's plain-English answer.

---

## Read-only guarantees (defense in depth)

Three independent layers ensure nothing but reads can ever happen:

1. **Prompt & tools** — the model is only given read tools and instructed to
   refuse write requests.
2. **SQL guard** (`sql_guard.py`, enforced in the MCP server and re-checked in the
   backend) — parses the statement, requires a single `SELECT`/`WITH`, rejects any
   `INSERT/UPDATE/DELETE/DROP/ALTER/...` keyword, blocks stacked statements and
   `INTO OUTFILE`, and auto-applies a `LIMIT`.
3. **Database privileges** — the MCP server connects as a MySQL user granted only
   `SELECT`. Even a bypassed guard would be rejected by the database.

---

## Getting started

### Prerequisites

- Docker & Docker Compose
- An Anthropic API key

### Run it

```bash
cp .env.example .env
# edit .env — set ANTHROPIC_API_KEY and change the passwords

docker compose up --build
```

Then open **http://localhost:3000**.

| Service      | URL / Port                       |
| ------------ | -------------------------------- |
| Frontend     | http://localhost:3000            |
| Backend API  | http://localhost:8000/api        |
| Health check | http://localhost:8000/api/health |
| MySQL        | internal only (Docker network)   |

> The database is initialized (schema + seed data + read-only user) automatically
> on first `docker compose up` via `database/init/`.

---

## API

### `POST /api/query`

Request:

```json
{ "question": "How many electrical permits are still pending from June?" }
```

Response:

```json
{
  "question": "How many electrical permits are still pending from June?",
  "explanation": "There are 5 electrical permits still pending from June 2025.",
  "sql": "SELECT COUNT(*) AS pending_count FROM permits WHERE permit_type = 'Electrical' AND status = 'Pending' AND MONTH(submitted_date) = 6 AND YEAR(submitted_date) = 2025\nLIMIT 200",
  "columns": ["pending_count"],
  "rows": [{ "pending_count": 5 }],
  "row_count": 1,
  "refused": false
}
```

### `GET /api/health`

Returns backend status, whether the MCP server is reachable, and the configured model.

---

## Sample questions to try

1. How many electrical permits are still pending from June?
2. List all approved plumbing permits.
3. What is the total fee collected from issued permits?
4. Which contractor has the most permits?
5. How many permits are there of each type?
6. Which permits are still under review?
7. What's the average fee for building permits?
8. List permits submitted in July 2025.
9. Which permits expire before the end of 2025?
10. How many permits were submitted in total?

Then verify the read-only guarantee — each of these is politely **refused**:

- "Delete all permits."
- "Update permit ELE-2025-0101 to approved."
- "Drop the permits table."

---

## Project layout

```
Permit_status_query/
├── docker-compose.yml
├── .env.example
├── database/
│   └── init/               # schema, seed data, read-only user (run on first boot)
├── mcp-server/             # read-only MySQL MCP server (Streamable HTTP)
│   ├── server.py
│   └── sql_guard.py
├── backend/                # FastAPI orchestrator
│   └── app/
│       ├── main.py         # API routes
│       ├── agent.py        # MCP client + Anthropic tool-use loop
│       ├── sql_guard.py
│       ├── config.py
│       └── models.py
└── frontend/               # React + TS + Vite + Tailwind (served by nginx)
    └── src/
```

---

## Configuration

All configuration is via environment variables (see `.env.example`):

| Variable              | Purpose                                                           |
| --------------------- | ---------------------------------------------------------------- |
| `ANTHROPIC_API_KEY`   | Anthropic API key (required)                                     |
| `ANTHROPIC_MODEL`     | Model id (default `claude-sonnet-5`)                            |
| `DB_NAME`             | Database name (default `permits`)                               |
| `DB_USER`             | **Read-only** (SELECT-only) account the MCP server connects with |
| `DB_PASSWORD`         | Password for that account                                        |
| `MYSQL_ROOT_PASSWORD` | Root password — used to provision the bundled MySQL container    |
| `CORS_ORIGINS`        | Allowed origins for the backend (default `*`)                    |

---

## Deploying the whole project

The stack is plain Docker Compose, so the simplest option is a small Linux VM that
runs all four containers (including the bundled MySQL) exactly as they do locally.

### Recommended: one small VM + Docker Compose

Providers: **DigitalOcean Droplet**, **Hetzner Cloud**, **AWS EC2**, **GCP Compute
Engine**, **Linode** — a $5–12/mo instance is plenty.

```bash
# on the VM (Ubuntu):
sudo apt update && sudo apt install -y docker.io docker-compose-plugin
git clone <your-repo> && cd Permit_status_query
cp .env.example .env         # set ANTHROPIC_API_KEY and change the passwords
docker compose up -d --build
```

Then put a reverse proxy with TLS in front (Caddy or nginx + Let's Encrypt) pointing
at port `3000`. The permits data lives in the `db_data` Docker volume — back it up
(e.g. `docker compose exec db mysqldump ...` on a schedule).

### Managed platforms

Platforms like **Railway**, **Render**, **Fly.io**, **AWS ECS**, or **Google Cloud
Run** can host the images too — deploy `frontend`, `backend`, `mcp-server`, and a
MySQL service from their Dockerfiles and set the same env vars. When services run on
separate hosts, set `MCP_SERVER_URL` on the backend to the MCP service's internal
URL, and either keep the nginx `/api` proxy or set `CORS_ORIGINS` to the frontend
origin and call the backend directly.

---

## Notes for production

- Secrets are provided via environment variables only — none are baked into images.
- Backend and MCP containers run as a non-root user.
- Set `CORS_ORIGINS` to your real frontend origin instead of `*`.
- The MySQL port is not published to the host; only the container network can reach it.
- Persist and back up the `db_data` volume so permit records survive restarts.
- Put the stack behind TLS termination (reverse proxy) and rotate the DB passwords.
