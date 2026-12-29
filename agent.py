"""MCP client + agent loop: plan -> call tool -> observe -> decide.

The planner is rule-based and transparent; an LLM planner could replace
it later without changing the MCP tool interface.
"""
import json
import subprocess
import sys


class MCPClient:
    def __init__(self):
        self.proc = subprocess.Popen(
            [sys.executable, "mcp_server.py"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        self._id = 0

    def call(self, method, params=None):
        self._id += 1
        self.proc.stdin.write(json.dumps(
            {"jsonrpc": "2.0", "id": self._id, "method": method, "params": params or {}}) + "\n")
        self.proc.stdin.flush()
        return json.loads(self.proc.stdout.readline())["result"]

    def tool(self, name, arguments):
        result = self.call("tools/call", {"name": name, "arguments": arguments})
        return json.loads(result["content"][0]["text"])


def run(message: str) -> dict:
    client = MCPClient()
    discovered = [t["name"] for t in client.call("tools/list")["tools"]]
    classification = client.tool("classify_intent", {"message": message})
    intent, confidence = classification["intent"], classification["confidence"]
    article = client.tool("search_knowledge_base", {"intent": intent})
    draft = client.tool("draft_reply", {"message": message, "intent": intent})
    escalation = client.tool("decide_escalation", {"message": message, "confidence": confidence})
    summary = client.tool("summarize_ticket",
                          {"message": message, "intent": intent, "escalate": escalation["escalate_to_human"]})
    return {"discovered_tools": discovered, "classification": classification,
            "knowledge_base": article, "draft": draft,
            "escalation": escalation, "ticket": summary}


if __name__ == "__main__":
    msg = " ".join(sys.argv[1:]) or "I was charged twice and need a refund for this invoice."
    print(json.dumps(run(msg), indent=2))
