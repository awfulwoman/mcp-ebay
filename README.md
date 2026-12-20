# mcp-ebay

Standalone MCP server with the two eBay tools that split out of [Gateway](https://github.com/awfulwoman/gateway) (the gateway MCP split, [meta#78](https://github.com/awfulwoman/meta/issues/78)): read-only eBay listings and search via eBay's official Browse API, called with an application (client-credentials) token only — no eBay user login involved, and nothing on eBay is ever written or bought. 2 tools, served as a stateless streamable-HTTP MCP at `/mcp`, gated by per-caller bearer tokens.

## Tools (2 total)

| Tool | Description |
|---|---|
| `get_ebay_listing` | Get an eBay listing's details: title, price, condition, seller, location, shipping, returns, item specifics, description (as plain text) and images. Accepts an item URL from any eBay site (tracking params are fine), an ebay.io / ebay.us short link, or a bare item ID. The marketplace (and so currency and shipping context) follows the URL's domain. |
| `search_ebay` | Search eBay listings by keyword. `sort`: "price", "-price", "newlyListed", "endingSoonest" (default: best match). `filter` uses Browse API syntax, comma separated, e.g. "price:[10..50],priceCurrency:EUR", "buyingOptions:{AUCTION}", "conditions:{USED}", "itemLocationCountry:DE". `marketplace` is an ID like EBAY_DE or EBAY_GB (default from config). Page with `offset`. |

## Running

```bash
# Install dependencies
uv sync

# HTTP mode (stateless MCP, default) — listens on the configured host/port
uv run mcp-ebay

# stdio mode (spawned on demand)
uv run mcp-ebay --transport stdio
```

### Docker

```bash
docker build -t mcp-ebay .
docker run -d --name mcp-ebay -p 4206:4206 --env-file .env \
  -e MCP_EBAY_SERVER__HOST=0.0.0.0 mcp-ebay
```

The image runs as a non-root `app` user (uid 1000) and owns
`/var/log/mcp-ebay` for the usage log.

## Configuration

All config via environment variables (or `.env` file):

| Variable | Description |
|---|---|
| `MCP_EBAY_EBAY__CLIENT_ID` / `__CLIENT_SECRET` | eBay developer keyset (client credentials from [developer.ebay.com](https://developer.ebay.com)) for the application token the Browse API requires. |
| `MCP_EBAY_EBAY__MARKETPLACE` | Marketplace ID used when the input gives none to infer one from: a bare item ID, or a search (default `EBAY_DE`). |
| `MCP_EBAY_SERVER__HOST` | HTTP server bind address (default 127.0.0.1). |
| `MCP_EBAY_SERVER__PORT` | HTTP server port (default 4206). |
| `MCP_EBAY_SERVER__AUTH_TOKENS` | Comma-separated bearer tokens required on `/mcp`. Each entry is `label:secret` (label names the caller in the usage log); a bare `secret` gets an auto label. Unset = auth disabled (startup warning). |
| `MCP_EBAY_USAGE_LOG__ENABLED` | Log one JSON line per `/mcp` request (default `true`). |
| `MCP_EBAY_USAGE_LOG__PATH` | Also append pure JSONL to this rotating file (default empty: stdout-only, like gateway; the deployment sets it to `/var/log/mcp-ebay/usage.jsonl`). |
| `MCP_EBAY_USAGE_LOG__MAX_BYTES` / `__BACKUPS` | Rotation size and kept-file count (defaults 10 MiB, 5). |

## Auth model

Every `/mcp` request must carry `Authorization: Bearer <token>`. Callers are
identified per purpose with `label:secret` entries in
`MCP_EBAY_SERVER__AUTH_TOKENS` — one token per agent (`opencode`, `claude`,
`hermes`), each its own secret field on 1Password's **App - MCP Ebay** item — and
the label, IP, tool and full arguments of every call are logged by the usage
middleware, so audit trails name the caller.

```json
{"ts":"2026-12-20T21:00:00.000000Z","caller":"opencode","ip":"172.17.0.1",
 "ua":"mcp/1.0","status":200,"duration_ms":9.3,
 "method":"tools/call","tool":"search_ebay","args":{"query":"makita"},"rpc_id":3}
```
