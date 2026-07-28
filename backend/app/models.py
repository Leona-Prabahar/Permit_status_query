"""Request/response schemas for the API."""
from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=1000,
                          description="A plain-English question about permits.")


class QueryResponse(BaseModel):
    question: str
    explanation: str = Field(..., description="Plain-English answer for staff.")
    sql: str | None = Field(None, description="The read-only SELECT that was run.")
    columns: list[str] = Field(default_factory=list)
    rows: list[dict[str, Any]] = Field(default_factory=list)
    row_count: int = 0
    refused: bool = Field(
        False,
        description="True when the request asked for a non-read operation and was declined.",
    )


class HealthResponse(BaseModel):
    status: str
    mcp_connected: bool
    model: str
