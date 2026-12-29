# Customer Support Triage Agent — AI Agent + MCP

An AI-agent-style application that triages a customer support message:
classifies its intent, finds the matching help article, drafts a reply,
decides whether a human should take over, and summarizes the ticket.
The tools are exposed through the **Model Context Protocol (MCP)** so
any MCP-compatible AI client can discover and call them.

## Architecture

```
agent.py (MCP client + agent loop) --JSON-RPC 2.0 over stdio--> mcp_server.py --> tools.py
```

- `tools.py` — pure Python logic, no dependencies.
- `mcp_server.py` — minimal MCP server: `initialize`, `tools/list`, `tools/call`, `ping`.
- `agent.py` — MCP client running plan -> call tool -> observe -> decide.

## MCP tools exposed

| Tool | What it does |
|---|---|
| `classify_intent` | billing / technical / account / delivery / general + confidence |
| `search_knowledge_base` | Help article for the intent |
| `draft_reply` | Customer reply drafted from message + article |
| `decide_escalation` | Human handoff on urgent words or low confidence |
| `summarize_ticket` | One-line summary, intent, priority |

## How to run

Python 3.10+ standard library only, no installation or API key.

```bash
python3 agent.py "I was charged twice and need a refund urgently"
python3 -m unittest discover tests   # 9 tests
```

## Design choices I can explain

1. **Human-in-the-loop escalation** — urgent/sensitive words or low
   classification confidence route the ticket to a human instead of
   auto-replying. This is the safety rule real support agents need.
2. **Transparent confidence** — confidence = winning intent score /
   total keyword matches. No black box; every number is traceable.
3. **MCP separation** — the agent (client) decides which tool to call;
   the server decides how it runs. Same pattern as production agents.
4. **Stdlib only** — runs anywhere, offline, no API key.

## Honest limits

- Classification is keyword-based, not semantic/embedding-based (yet).
- The planner is rule-based; an LLM planner is the next step.
- The knowledge base is a small built-in set, not a live help centre.
- Personal project, not a production system.

## Future improvements

Embeddings for semantic intent matching, an LLM planner, a real
knowledge-base API, and ticket storage in SQLite.
