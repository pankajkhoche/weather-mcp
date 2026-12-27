"""Small wrapper around the National Weather Service API (api.weather.gov).

NWS only covers the US, and it asks every client to send a User-Agent.
No API key needed.
"""

import logging
from typing import Any

import httpx2

from weather_mcp import __version__

log = logging.getLogger(__name__)

NWS_API_BASE = "https://api.weather.gov"
# NWS wants something they can contact you through if a client misbehaves.
USER_AGENT = f"weather-mcp/{__version__} (github.com/pankajkhoche/weather-mcp)"

US_STATES = {
    "AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "FL", "GA", "HI", "ID",
    "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD", "MA", "MI", "MN", "MS",
    "MO", "MT", "NE", "NV", "NH", "NJ", "NM", "NY", "NC", "ND", "OH", "OK",
    "OR", "PA", "RI", "SC", "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV",
    "WI", "WY", "DC", "PR", "GU", "VI", "AS", "MP",
}


async def fetch(url: str) -> dict[str, Any] | None:
    """GET a NWS endpoint. Returns None on any failure so callers can decide what to say."""
    headers = {"User-Agent": USER_AGENT, "Accept": "application/geo+json"}
    async with httpx2.AsyncClient(follow_redirects=True) as client:
        try:
            resp = await client.get(url, headers=headers, timeout=30.0)
            resp.raise_for_status()
            return resp.json()
        except Exception as exc:
            log.warning("NWS request failed for %s: %s", url, exc)
            return None


def format_alert(feature: dict) -> str:
    props = feature.get("properties", {})
    return (
        f"Event: {props.get('event', 'Unknown')}\n"
        f"Area: {props.get('areaDesc', 'Unknown')}\n"
        f"Severity: {props.get('severity', 'Unknown')}\n"
        f"Description: {props.get('description') or 'No description available'}\n"
        f"Instructions: {props.get('instruction') or 'No specific instructions provided'}"
    )


def format_period(period: dict) -> str:
    wind = f"{period.get('windSpeed', 'Unknown')} {period.get('windDirection', '')}".strip()
    summary = period.get("detailedForecast") or period.get("shortForecast", "n/a")
    return (
        f"{period.get('name', 'Unknown')}:\n"
        f"Temperature: {period.get('temperature', '?')}°{period.get('temperatureUnit', 'F')}\n"
        f"Wind: {wind}\n"
        f"Forecast: {summary}"
    )
