"""Application configuration loaded from environment variables."""
from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Anthropic
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-5"
    max_tokens: int = 4096
    # Cap the agentic tool-use loop so a misbehaving turn can't run forever.
    max_tool_iterations: int = 6

    # MCP server (Streamable HTTP endpoint)
    mcp_server_url: str = "http://mcp-server:8001/mcp"

    # CORS — comma separated origins ("*" allows all, for local/dev)
    cors_origins: str = "*"


settings = Settings()
