# weather-mcp

A small [Model Context Protocol](https://modelcontextprotocol.io) server that lets AI assistants like Claude look up live US weather forecasts and active weather alerts.

It wraps the free [National Weather Service API](https://www.weather.gov/documentation/services-web-api), so there's no API key to set up.

## Tools

| Tool | What it does | Arguments |
|------|--------------|-----------|
| `get_alerts` | Active weather alerts for a US state | `state`: two-letter code, e.g. `TX` |
| `get_forecast` | Forecast for the next 5 periods at a location | `latitude`, `longitude` |

Once it's connected, you can ask things like:

- "What's the weather in Sacramento this week?"
- "Are there any active weather alerts in Texas?"

> NWS only covers the United States and its territories. Coordinates outside the US return an error.

## Requirements

- Python 3.10+
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) 2.0+ (installed automatically)

## Setup

With [uv](https://docs.astral.sh/uv/):

```bash
git clone https://github.com/pankajkhoche/weather-mcp.git
cd weather-mcp
uv sync
uv run weather-mcp
```

Or with plain pip:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e .
weather-mcp
```

The server talks over stdio, so running it by hand just waits for input. To actually use it, connect it to an MCP client.

## Connecting to Claude Desktop

Open the Claude Desktop config file and create it if it doesn't exist:

- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Windows: `%APPDATA%\Claude\claude_desktop_config.json`
- Linux: `~/.config/Claude/claude_desktop_config.json`

Add the server under `mcpServers`:

```json
{
  "mcpServers": {
    "weather": {
      "command": "uv",
      "args": ["--directory", "/ABSOLUTE/PATH/TO/weather-mcp", "run", "weather-mcp"]
    }
  }
}
```

If you used pip instead of uv, point straight at the venv's executable:

```json
{
  "mcpServers": {
    "weather": {
      "command": "/ABSOLUTE/PATH/TO/weather-mcp/.venv/bin/weather-mcp"
    }
  }
}
```

On Windows that path is `C:\\path\\to\\weather-mcp\\.venv\\Scripts\\weather-mcp.exe`. Remember the double backslashes.

Fully quit and restart Claude Desktop. The weather tools should show up in the tools menu.

### Claude Code

```bash
claude mcp add weather -- uv --directory /ABSOLUTE/PATH/TO/weather-mcp run weather-mcp
```

## Testing it

Try the tools interactively with the MCP Inspector:

```bash
npx @modelcontextprotocol/inspector uv --directory . run weather-mcp
```

Run the unit tests. They mock the NWS API, so no network is needed:

```bash
uv run pytest
```

## Notes

I started from the official [Build an MCP server](https://modelcontextprotocol.io/docs/2026-07-28/develop/build-server) guide and added input validation, friendlier errors and tests on top.

One thing that tripped me up: over stdio, stdout *is* the protocol channel, so a stray `print()` breaks the server. All logging goes to stderr.

## License

MIT
