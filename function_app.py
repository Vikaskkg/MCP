"""
Azure Function App entry point.

The MCP server is exposed via Streamable HTTP transport (POST /mcp).
Azure Functions v2 Python uses the ASGI middleware to bridge the request
into the Starlette app that FastMCP creates internally.
"""

import azure.functions as func
from mcp_server import mcp

# Build the Starlette ASGI app from FastMCP's streamable HTTP transport.
# This creates two routes under the app:
#   POST /mcp  – handles JSON-RPC tool calls (initialize, tools/call, etc.)
#   GET  /mcp  – optional SSE stream for server-sent events
_asgi_app = mcp.streamable_http_app()

app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)


@app.route(route="mcp/{*path}", methods=["GET", "POST", "DELETE"])
async def mcp_handler(req: func.HttpRequest, context: func.Context) -> func.HttpResponse:
    """
    Single Azure Function that forwards all /mcp/* traffic to FastMCP's ASGI app.
    The wildcard path captures the MCP session sub-paths automatically.
    """
    return await func.AsgiMiddleware(_asgi_app).handle_async(req, context)
