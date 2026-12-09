# MCP server

The shop's tools as an [MCP](https://modelcontextprotocol.io) server, so any MCP client (Claude Desktop, an IDE,
another team's agent) can use them. It reuses the chat API's tool layer (`services/rag/agent/tools.py`), catalog
and retriever: one implementation, one set of rules, two front doors (HTTP chat API, MCP).

```bash
pip install "mcp>=1.10,<2"
python -m serving.mcp_server.smoke_client                    # starts the server over stdio, calls each tool
python -m serving.mcp_server.smoke_client --customer CUS21639   # as a signed-in customer
python -m pytest -q tests/rag/test_mcp_server.py             # in-memory client session, no Qdrant / LLM
```

| tool | source |
|---|---|
| `search_products(query, top_k, brand, max_price)` | hybrid retriever + reranker (needs Qdrant free: stop the API, or use a Qdrant server) |
| `get_product(asin)` | local catalog + ERP list price |
| `calculate_price_quote(product_id, destination_hub, quantity, promo_code)` | ERP |
| `check_multi_warehouse_stock(product_id, quantity, preferred_hub)` | ERP |
| `get_order_status(order_id)` | ERP, for the server's signed-in customer only |

Security (same as the API):

* **On-behalf-of.** `get_order_status` has no customer argument. The server acts for `MCP_CUSTOMER_ID`, set by
  whoever launched it for an authenticated user. Signed out gets "sign in". Another customer's order gets the same
  reply as an unknown ID. An extra `customer_id` argument changes nothing (tested).
* **Seller text is data.** Titles and features go through `guardrails.sanitize_listing` before reaching the
  client's model. The output says how many planted instructions were removed.
* **Numbers come from tools.** Prices, totals and stock are ERP outputs, returned unchanged.
* **stdio.** stdout carries the protocol, so logs go to stderr.

Example Claude Desktop config (`claude_desktop_config.json`):

```json
{"mcpServers": {"shop": {
  "command": "/path/to/python",
  "args": ["-m", "serving.mcp_server.server"],
  "cwd": "/path/to/shopping-assistant",
  "env": {"MCP_CUSTOMER_ID": "CUS21639"}
}}}
```

Not done: the stdio server gets its customer at launch, which fits one user per process. A shared remote server
(streamable HTTP) would take the customer from the client's OAuth token on each request.
