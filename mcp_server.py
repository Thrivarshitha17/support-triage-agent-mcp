"""Minimal MCP server: JSON-RPC 2.0 over stdio.

Supports initialize, tools/list, tools/call and ping, exposing the
support-triage tools so any MCP-compatible client can discover them.
"""
import json
import sys

import tools

TOOL_DEFS = [
    ("classify_intent", "Classify a support message into billing/technical/account/delivery/general with a confidence score.", ["message"]),
    ("search_knowledge_base", "Return the help article for an intent.", ["intent"]),
    ("draft_reply", "Draft a customer reply from the message and intent.", ["message", "intent"]),
    ("decide_escalation", "Decide whether a human should handle the ticket.", ["message", "confidence"]),
    ("summarize_ticket", "Summarize the ticket with intent and priority.", ["message", "intent", "escalate"]),
]
FUNCS = {name: getattr(tools, name) for name, _, _ in TOOL_DEFS}


def handle(req: dict) -> dict:
    method, rid = req.get("method"), req.get("id")
    if method == "initialize":
        result = {"protocolVersion": "2024-11-05", "serverInfo": {"name": "support-triage-agent", "version": "1.0"}}
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": [
            {"name": n, "description": d,
             "inputSchema": {"type": "object", "properties": {a: {"type": "string"} for a in args}, "required": args}}
            for n, d, args in TOOL_DEFS]}
    elif method == "tools/call":
        params = req.get("params", {})
        name, args = params.get("name"), params.get("arguments", {})
        if name not in FUNCS:
            return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32602, "message": f"Unknown tool: {name}"}}
        result = {"content": [{"type": "text", "text": json.dumps(FUNCS[name](**args))}]}
    else:
        return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": f"Unknown method: {method}"}}
    return {"jsonrpc": "2.0", "id": rid, "result": result}


if __name__ == "__main__":
    for line in sys.stdin:
        line = line.strip()
        if line:
            print(json.dumps(handle(json.loads(line))), flush=True)
