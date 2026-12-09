"""Start the MCP server as a subprocess over stdio (as a desktop client would), list its tools and call a few.

    python -m serving.mcp_server.smoke_client                    # signed out
    python -m serving.mcp_server.smoke_client --customer CUS21639   # as one customer
    python -m serving.mcp_server.smoke_client --search "duffle bag for gym"   # needs Qdrant free (API stopped)
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[2]


async def main(customer: str | None, search: str | None) -> None:
    env = {**os.environ, "MCP_LOG_LEVEL": "WARNING"}
    if customer:
        env["MCP_CUSTOMER_ID"] = customer
    params = StdioServerParameters(command=sys.executable, args=["-m", "serving.mcp_server.server"],
                                   env=env, cwd=str(ROOT))
    async with stdio_client(params) as (read, write), ClientSession(read, write) as s:
        await s.initialize()
        tools = (await s.list_tools()).tools
        print("tools:", ", ".join(t.name for t in tools))
        calls = [("get_product", {"asin": "B0CMTFG7VQ"}),
                 ("calculate_price_quote", {"product_id": "B0CMTFG7VQ", "destination_hub": "HN_HUB"}),
                 ("check_multi_warehouse_stock", {"product_id": "B0CMTFG7VQ", "quantity": 2}),
                 ("get_order_status", {"order_id": "ORD100557"})]
        if search:
            calls.insert(0, ("search_products", {"query": search, "top_k": 3}))
        for name, args in calls:
            res = await s.call_tool(name, args)
            text = res.content[0].text if res.content else ""
            try:
                text = json.dumps(json.loads(text), ensure_ascii=False)
            except ValueError:
                pass
            print(f"\n{name}({args}){' ERROR' if res.isError else ''}\n  {text[:400]}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--customer", help="MCP_CUSTOMER_ID for the server (the signed-in customer)")
    ap.add_argument("--search", help="also run search_products with this query")
    a = ap.parse_args()
    asyncio.run(main(a.customer, a.search))
