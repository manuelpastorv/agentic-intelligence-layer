# Optional MCP bridge

The CLI remains the primary interface. A small read-only JSON-RPC stdio adapter exposes `intelligence_query` and `intelligence_status`. Run it locally with the starter on the Python import path:

```sh
cd /absolute/path/to/agentic-intelligence-layer
python3 -m ail.mcp_server --workspace /absolute/path/to/private-workspace
```

Use your client's local MCP configuration. For example, a client accepting command/args configuration can launch the module after changing its working directory to the cloned starter. An alternative is `python3 -m ail.mcp_server` with an environment variable `PYTHONPATH=/absolute/path/to/agentic-intelligence-layer`. Avoid committing absolute private paths.

Example Codex-style TOML (substitute actual absolute paths):

```toml
[mcp_servers.intelligence]
command = "python3"
args = ["-m", "ail.mcp_server", "--workspace", "/absolute/path/to/private-workspace"]
env = { PYTHONPATH = "/absolute/path/to/agentic-intelligence-layer" }
```

Example Claude Code-style JSON (substitute actual paths):

```json
{
  "mcpServers": {
    "intelligence": {
      "command": "python3",
      "args": ["-m", "ail.mcp_server", "--workspace", "/absolute/path/to/private-workspace"],
      "env": {"PYTHONPATH": "/absolute/path/to/agentic-intelligence-layer"}
    }
  }
}
```

The unit and subprocess tests exercise an initialize/list/call exchange; a live connection with specific provider releases has not been tested. If your client does not load the adapter, use the same CLI. The adapter does not transmit to any external endpoint, but a connected agent/provider may see the returned evidence; use it only with authorized data and trusted clients.
