"""FastAPI application — the single entry point the frontend talks to.

The frontend calls POST /api/query with a plain-English question; the backend
orchestrates the MCP + Anthropic interaction and returns the generated SQL,
result rows, and a plain-English explanation.
"""
from __future__ import annotations

import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

from .agent import AgentError, answer_question
from .config import settings
from .models import HealthResponse, QueryRequest, QueryResponse

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("permit.api")

app = FastAPI(
    title="Permit Status Query API",
    description="Natural-language, read-only querying of the county permits database.",
    version="1.0.0",
)

_origins = ["*"] if settings.cors_origins.strip() == "*" else [
    o.strip() for o in settings.cors_origins.split(",") if o.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    mcp_connected = False
    try:
        async with streamable_http_client(settings.mcp_server_url) as (r, w, _):
            async with ClientSession(r, w) as session:
                await session.initialize()
                await session.list_tools()
                mcp_connected = True
    except Exception as exc:  # noqa: BLE001 — health probe should never raise
        logger.warning("MCP health check failed: %s", exc)

    return HealthResponse(
        status="ok",
        mcp_connected=mcp_connected,
        model=settings.anthropic_model,
    )


@app.post("/api/query", response_model=QueryResponse)
async def query(request: QueryRequest) -> QueryResponse:
    if not settings.anthropic_api_key:
        raise HTTPException(
            status_code=500,
            detail="Server is not configured with an ANTHROPIC_API_KEY.",
        )
    try:
        result = await answer_question(request.question.strip())
    except AgentError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001
        logger.exception("Query failed")
        raise HTTPException(
            status_code=502,
            detail=f"Failed to process the question: {exc}",
        ) from exc

    return QueryResponse(**result)
