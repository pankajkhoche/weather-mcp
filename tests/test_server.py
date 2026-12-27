import pytest
from mcp.server.mcpserver.exceptions import ToolError

from weather_mcp import nws, server


def test_format_alert_handles_missing_fields():
    text = nws.format_alert({"properties": {"event": "Flood Watch"}})
    assert "Event: Flood Watch" in text
    assert "Area: Unknown" in text
    assert "No specific instructions provided" in text


def test_format_period():
    text = nws.format_period({
        "name": "Tonight",
        "temperature": 54,
        "temperatureUnit": "F",
        "windSpeed": "5 mph",
        "windDirection": "NW",
        "detailedForecast": "Clear skies.",
    })
    assert text.startswith("Tonight:")
    assert "54°F" in text
    assert "Wind: 5 mph NW" in text
    assert "Forecast: Clear skies." in text


async def test_get_alerts_rejects_bad_state():
    with pytest.raises(ToolError):
        await server.get_alerts("XX")


async def test_get_alerts_no_alerts(monkeypatch):
    async def fake_fetch(url):
        assert url.endswith("/alerts/active/area/CA")
        return {"features": []}

    monkeypatch.setattr(nws, "fetch", fake_fetch)
    assert await server.get_alerts(" ca ") == "No active alerts for CA."


async def test_get_alerts_joins_multiple(monkeypatch):
    async def fake_fetch(url):
        return {"features": [
            {"properties": {"event": "Heat Advisory"}},
            {"properties": {"event": "Red Flag Warning"}},
        ]}

    monkeypatch.setattr(nws, "fetch", fake_fetch)
    out = await server.get_alerts("TX")
    assert "Heat Advisory" in out and "Red Flag Warning" in out
    assert out.count("---") == 1


async def test_get_alerts_api_down(monkeypatch):
    async def fake_fetch(url):
        return None

    monkeypatch.setattr(nws, "fetch", fake_fetch)
    with pytest.raises(ToolError, match="Unable to fetch alerts"):
        await server.get_alerts("NY")


async def test_get_forecast_rejects_bad_coords():
    with pytest.raises(ToolError):
        await server.get_forecast(120, 0)


async def test_get_forecast_outside_us(monkeypatch):
    async def fake_fetch(url):
        return None

    monkeypatch.setattr(nws, "fetch", fake_fetch)
    with pytest.raises(ToolError, match="only covers US"):
        await server.get_forecast(51.5, -0.12)


async def test_get_forecast_missing_forecast_url(monkeypatch):
    async def fake_fetch(url):
        return {"properties": {}}

    monkeypatch.setattr(nws, "fetch", fake_fetch)
    with pytest.raises(ToolError, match="forecast URL"):
        await server.get_forecast(38.58, -121.49)


async def test_get_forecast_limits_periods(monkeypatch):
    periods = [{"name": f"P{i}", "temperature": i, "detailedForecast": "ok"} for i in range(10)]

    async def fake_fetch(url):
        if "/points/" in url:
            return {"properties": {"forecast": "https://example.test/forecast"}}
        return {"properties": {"periods": periods}}

    monkeypatch.setattr(nws, "fetch", fake_fetch)
    out = await server.get_forecast(38.58, -121.49)
    assert out.count("---") == server.MAX_PERIODS - 1
    assert "P5" not in out
