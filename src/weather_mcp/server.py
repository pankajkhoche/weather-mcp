import logging

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from weather_mcp import nws

# stdout is the JSON-RPC channel when running over stdio, so logs go to stderr.
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger(__name__)

mcp = MCPServer("weather")

MAX_PERIODS = 5


@mcp.tool()
async def get_alerts(state: str) -> str:
    """Get active weather alerts for a US state.

    Args:
        state: Two-letter US state code (e.g. CA, NY)
    """
    code = state.strip().upper()
    if code not in nws.US_STATES:
        raise ToolError(f"'{state}' isn't a valid two-letter US state code.")

    data = await nws.fetch(f"{nws.NWS_API_BASE}/alerts/active/area/{code}")
    if not data or "features" not in data:
        raise ToolError("Unable to fetch alerts from the National Weather Service.")

    if not data["features"]:
        return f"No active alerts for {code}."

    return "\n---\n".join(nws.format_alert(f) for f in data["features"])


@mcp.tool()
async def get_forecast(latitude: float, longitude: float) -> str:
    """Get the weather forecast for a location in the US.

    Args:
        latitude: Latitude of the location
        longitude: Longitude of the location
    """
    if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
        raise ToolError("Latitude must be in [-90, 90] and longitude in [-180, 180].")

    # NWS needs two hops: coordinates -> grid point -> forecast URL.
    points = await nws.fetch(f"{nws.NWS_API_BASE}/points/{latitude:.4f},{longitude:.4f}")
    if not points:
        raise ToolError(
            f"No forecast data for {latitude}, {longitude}. "
            "The NWS API only covers US locations."
        )

    forecast_url = points.get("properties", {}).get("forecast")
    if not forecast_url:
        raise ToolError("NWS didn't return a forecast URL for this location.")

    forecast = await nws.fetch(forecast_url)
    if not forecast:
        raise ToolError("Unable to fetch the detailed forecast.")

    periods = forecast.get("properties", {}).get("periods", [])
    if not periods:
        raise ToolError("No forecast periods available.")

    return "\n---\n".join(nws.format_period(p) for p in periods[:MAX_PERIODS])


def main() -> None:
    log.info("Starting weather MCP server on stdio")
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
