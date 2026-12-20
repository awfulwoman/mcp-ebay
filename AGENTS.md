# mcp-ebay

This surface is **read-only by design**: the two tools (`get_ebay_listing`,
`search_ebay`) fetch eBay listings and search results through the Browse API
with an application token. Never add buying, bidding, selling or any other
account actions to this server, and never widen a caller's scope without
Charlie.

All configuration arrives via `MCP_EBAY_*` environment variables (or `.env`).
Never hard-code endpoints, tokens or keyset credentials in code.
