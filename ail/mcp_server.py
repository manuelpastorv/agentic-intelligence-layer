"""Minimal read-only stdio MCP adapter. No network, model or write functions."""
import argparse
import json
import sys
from . import core

TOOLS = [
    {"name": "intelligence_query", "description": "Return source-bound evidence and uncertainty for a question.",
     "inputSchema": {"type": "object", "properties": {"question": {"type": "string"}, "scope": {"type": "string"}, "as_of": {"type": "string"}}, "required": ["question"], "additionalProperties": False}},
    {"name": "intelligence_status", "description": "Check local structural readiness and source fingerprint.",
     "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False}},
]


def handle(msg, path):
    method = msg.get("method")
    params = msg.get("params", {})
    if "id" not in msg:
        return None
    response = {"jsonrpc": "2.0", "id": msg["id"]}
    try:
        if method == "initialize":
            version = params.get("protocolVersion")
            result = {"protocolVersion": version if version in {"2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25"} else "2025-03-26",
                      "capabilities": {"tools": {}}, "serverInfo": {"name": "agentic-intelligence-layer", "version": "0.1.0"}}
        elif method == "ping":
            result = {}
        elif method == "tools/list":
            result = {"tools": TOOLS}
        elif method == "tools/call":
            name, args = params.get("name"), params.get("arguments", {})
            try:
                if name == "intelligence_query" and set(args) <= {"question", "scope", "as_of"} and isinstance(args.get("question"), str):
                    val = core.query(path, **args)
                elif name == "intelligence_status" and not args:
                    val = core.status(path)
                else:
                    raise core.LayerError("Unknown tool or invalid arguments.")
                result = {"content": [{"type": "text", "text": json.dumps(val, ensure_ascii=False)}], "isError": False}
            except (ValueError, TypeError, AttributeError, OSError) as exc:
                result = {"content": [{"type": "text", "text": str(exc)}], "isError": True}
        else:
            return {**response, "error": {"code": -32601, "message": "Method not found"}}
        return {**response, "result": result}
    except (TypeError, AttributeError, ValueError):
        return {**response, "error": {"code": -32602, "message": "Invalid params"}}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--workspace", required=True)
    args = p.parse_args()
    for line in sys.stdin:
        try:
            msg = json.loads(line)
            if not isinstance(msg, dict):
                raise ValueError("Expected object")
            result = handle(msg, args.workspace)
        except ValueError:
            result = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Invalid request"}}
        if result is not None:
            print(json.dumps(result, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
