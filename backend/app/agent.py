"""The orchestration layer.

Connects to the read-only MySQL MCP server, exposes its tools to Claude, and runs
a manual tool-use loop so the backend keeps full control of every query, captures
the exact SQL that ran, and enforces read-only behaviour before anything reaches
the client. The frontend never touches the database or the Anthropic API directly.
"""
from __future__ import annotations

import json
import logging
import re
from typing import Any

from anthropic import AsyncAnthropic
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

from .config import settings
from .sql_guard import SQLGuardError, sanitize_select

logger = logging.getLogger("permit.agent")

_WRITE_INTENT_RE = re.compile(
    r"\b(delete|drop|update|insert|alter|truncate|remove|modify|create|"
    r"grant|revoke|rename|replace|wipe|erase|set)\b",
    re.IGNORECASE,
)

SYSTEM_PROMPT_TEMPLATE = """\
You are a helpful assistant for county building-permit counter staff. Staff ask \
questions in plain English and you answer them using ONLY the read-only database \
tools provided.

Rules:
- You can ONLY read data. Use `run_select_query` with a single SELECT statement.
- NEVER attempt to insert, update, delete, or otherwise modify data or schema. \
There is no tool that can do this. If a user asks you to change, add, delete, or \
update anything, politely refuse and explain that this assistant is read-only and \
can only answer questions about existing permits.
- Prefer to answer with a single well-formed SELECT query. Add filters that match \
the user's intent (permit type, status, dates, contractors, etc.).
- When you have the query results, answer the user's question in one or two clear, \
plain-English sentences. Do not dump raw table markup — the results table is shown \
to the user separately. State the key number or finding directly.
- If a result set is empty, say so plainly.

Database schema:
{schema}

Notes on the data:
- `permit_type` is one of: Electrical, Plumbing, Mechanical, Building, Roofing, \
Solar, Demolition, Grading.
- `status` is one of: Pending, Under Review, Approved, Issued, Rejected, Expired, \
Withdrawn. "Still pending" means status = 'Pending'.
- Dates are stored as SQL DATE values; use MONTH()/YEAR() or ranges to filter by \
month. Most current sample data is from 2025.
"""


class AgentError(RuntimeError):
    """Raised when the agent cannot complete a request."""


def _tool_result_to_data(result: Any) -> dict:
    """Normalise an MCP call_tool result into a plain dict."""
    # Prefer the JSON text block (present on every FastMCP version).
    content = getattr(result, "content", None) or []
    for block in content:
        text = getattr(block, "text", None)
        if text:
            try:
                return json.loads(text)
            except json.JSONDecodeError:
                continue
    # Fall back to structured content if available.
    structured = getattr(result, "structuredContent", None)
    if isinstance(structured, dict):
        return structured.get("result", structured)
    return {"error": "Unreadable tool result."}


def _mcp_tools_to_anthropic(mcp_tools) -> list[dict]:
    tools = []
    for tool in mcp_tools:
        tools.append(
            {
                "name": tool.name,
                "description": tool.description or "",
                "input_schema": tool.inputSchema
                or {"type": "object", "properties": {}},
            }
        )
    return tools


async def answer_question(question: str) -> dict:
    """Translate a plain-English question into a read-only query and answer it."""
    client = AsyncAnthropic(api_key=settings.anthropic_api_key)

    async with streamablehttp_client(settings.mcp_server_url) as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools_result = await session.list_tools()
            anthropic_tools = _mcp_tools_to_anthropic(tools_result.tools)

            # Fetch the schema once to ground the model (fewer round-trips).
            schema_data = _tool_result_to_data(
                await session.call_tool("get_schema", {})
            )
            schema_text = schema_data.get("schema", "(schema unavailable)")
            system_prompt = SYSTEM_PROMPT_TEMPLATE.format(schema=schema_text)

            messages: list[dict] = [{"role": "user", "content": question}]
            last_query: dict | None = None
            response = None

            for _ in range(settings.max_tool_iterations):
                response = await client.messages.create(
                    model=settings.anthropic_model,
                    max_tokens=settings.max_tokens,
                    system=system_prompt,
                    tools=anthropic_tools,
                    messages=messages,
                )

                if response.stop_reason != "tool_use":
                    break

                messages.append({"role": "assistant", "content": response.content})

                tool_results = []
                for block in response.content:
                    if block.type != "tool_use":
                        continue
                    data = _tool_result_to_data(
                        await session.call_tool(block.name, block.input)
                    )
                    if block.name == "run_select_query" and "error" not in data:
                        last_query = data
                    tool_results.append(
                        {
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": json.dumps(data),
                            "is_error": "error" in data,
                        }
                    )
                messages.append({"role": "user", "content": tool_results})
            else:
                logger.warning("Tool-use loop hit the iteration cap.")

    explanation = _extract_text(response) if response else ""
    if not explanation:
        explanation = "I wasn't able to produce an answer for that request."

    refused = last_query is None and bool(_WRITE_INTENT_RE.search(question))

    result: dict = {
        "question": question,
        "explanation": explanation.strip(),
        "sql": None,
        "columns": [],
        "rows": [],
        "row_count": 0,
        "refused": refused,
    }

    if last_query is not None:
        # Final belt-and-suspenders read-only check on what we surface.
        sql = last_query.get("sql", "")
        try:
            sanitize_select(sql)
        except SQLGuardError:
            logger.error("Executed SQL failed the backend guard: %s", sql)
            result["explanation"] = (
                "The generated query was blocked by the read-only safety check."
            )
            result["refused"] = True
            return result

        result.update(
            sql=sql,
            columns=last_query.get("columns", []),
            rows=last_query.get("rows", []),
            row_count=last_query.get("row_count", 0),
        )

    return result


def _extract_text(response) -> str:
    return "".join(
        block.text for block in response.content if getattr(block, "type", "") == "text"
    )
