from typing import Annotated
from pydantic import BaseModel, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


def _split_csv(v):
    return [t.strip() for t in v.split(",") if t.strip()] if isinstance(v, str) else v


class EbayConfig(BaseModel):
    """Backs the eBay tools, which call eBay's Browse API directly with an
    application (client-credentials) token — no eBay user login involved.
    Keys come from a production keyset at developer.ebay.com. `marketplace`
    is used when the input carries no domain to infer one from (a bare item
    ID, or a search)."""
    client_id: str = ""
    client_secret: str = ""
    marketplace: str = "EBAY_DE"


class ServerConfig(BaseModel):
    host: str = "127.0.0.1"
    port: int = 4206
    # Each entry is `label:secret` or a bare secret (see mcp_ebay.auth.parse_clients).
    auth_tokens: Annotated[list[str], NoDecode] = []

    @field_validator("auth_tokens", mode="before")
    @classmethod
    def _split_tokens(cls, v):
        return _split_csv(v)


class UsageLogConfig(BaseModel):
    """Per-request `/mcp` usage logging. Always writes to stdout (lines prefixed
    `usage `); also appends pure JSONL to `path` when set, rotating it. The
    deployment sets the path in the container env; locally, unset means
    stdout-only (gateway's own default, and it keeps a bare local run from
    trying to write /var/log)."""
    enabled: bool = True
    path: str = ""
    max_bytes: int = 10_485_760
    backups: int = 5


class Config(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="MCP_EBAY_",
        env_nested_delimiter="__",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    ebay: EbayConfig = EbayConfig()
    server: ServerConfig = ServerConfig()
    usage_log: UsageLogConfig = UsageLogConfig()
