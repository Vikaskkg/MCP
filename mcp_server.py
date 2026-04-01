import os
import json
import httpx
from dotenv import load_dotenv

from mcp.server.fastmcp import FastMCP

# Load from local.settings.json (Azure Functions local dev settings)
_settings_path = os.path.join(os.path.dirname(__file__), "local.settings.json")
if os.path.exists(_settings_path):
    with open(_settings_path) as _f:
        _settings = json.load(_f)
    for _k, _v in _settings.get("Values", {}).items():
        os.environ.setdefault(_k, str(_v))
else:
    load_dotenv()

PORT=os.environ.get("PORT",8181)


mcp = FastMCP(
    "book4time-mcp",
    host="0.0.0.0", 
    port=PORT,
    stateless_http=True
)

BOOK4TIME_BASE_URL = "https://api.emea.book4time.com/Book4TimeAPI2/api"

def _get_headers() -> dict:
    """Read tokens from environment variables (Azure App Settings)."""
    api_token = os.environ.get("BOOK4TIME_API_TOKEN")
    account_token = os.environ.get("BOOK4TIME_ACCOUNT_TOKEN")
    if not api_token or not account_token:
        raise EnvironmentError(
            "Missing required env vars: BOOK4TIME_API_TOKEN and BOOK4TIME_ACCOUNT_TOKEN"
        )

    return {
        "accept": "application/json",
        "ApiToken": api_token,
        "AccountToken": account_token,
    }



@mcp.tool(description="MCP server exposing Book4Time spa/wellness API tools")
async def product(
    location_id: str = "11506000",
    online_enable: bool = True,
    exclude_activities: bool = True,
    include_day_pass_service_class: bool = False,
) -> dict:
    """
    Retrieve service groups (products) from the Book4Time API.

    Args:
        location_id: The Book4Time location ID to query.
        online_enable: Return only online-enabled services when True.
        exclude_activities: Exclude activity-type services when True.
        include_day_pass_service_class: Include day-pass service class when True.

    Returns:
        Parsed JSON response containing service groups.
    """
    params = {
        "locationId": location_id,
        "onlineEnable": str(online_enable).lower(),
        "excludeActivities": str(exclude_activities).lower(),
        "includeDayPassServiceClass": str(include_day_pass_service_class).lower(),
    }

    url = f"{BOOK4TIME_BASE_URL}/Service/GetServiceGroups"

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = client.build_request("GET", url, params=params, headers=_get_headers())
        r = await client.send(response)
        r.raise_for_status()
        return r.json()
if __name__ == "__main__":
    mcp.run(transport="streamable-http")
