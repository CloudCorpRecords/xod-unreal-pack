"""Raw client for Unreal Editor's built-in MCP server (registry entry B2).

No SDK needed: the editor's MCP server speaks JSON-RPC over loopback HTTP.
Handshake: `initialize` -> session id -> `tools/call` naming the server's
`call_tool` meta-tool, which dispatches to (toolset_name, tool_name, arguments).
`describe_toolsets` / `describe_tools` enumerate what a given engine build
actually exposes — that surface differs per build and must never be assumed,
so this client exposes discovery as a first-class operation.

Measured quirk (B2): an empty result body is a FAILURE, not an empty success.
This client raises UEClientError on empty content.
"""
from __future__ import annotations

import json
import urllib.request
import urllib.error


class UEClientError(RuntimeError):
    pass


class UEClient:
    def __init__(self, url: str = "http://127.0.0.1:8123/mcp", timeout: float = 120.0):
        self.url = url
        self.timeout = timeout
        self.session_id: str | None = None
        self._req_id = 0

    # -- transport ---------------------------------------------------------
    def _post(self, payload: dict) -> dict:
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(self.url, data=data, method="POST")
        req.add_header("Content-Type", "application/json")
        req.add_header("Accept", "application/json, text/event-stream")
        if self.session_id:
            req.add_header("Mcp-Session-Id", self.session_id)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                sid = resp.headers.get("Mcp-Session-Id")
                if sid:
                    self.session_id = sid
                raw = resp.read().decode("utf-8")
        except urllib.error.URLError as e:
            raise UEClientError(f"editor MCP unreachable at {self.url}: {e}") from e
        if not raw.strip():
            raise UEClientError("editor MCP returned an empty body (treated as failure, per registry B2)")
        # Streamable-HTTP responses may arrive as SSE frames; take the last data: line.
        if raw.lstrip().startswith("event:") or "\ndata:" in raw:
            lines = [ln[5:].strip() for ln in raw.splitlines() if ln.startswith("data:")]
            if not lines:
                raise UEClientError("SSE response carried no data frame")
            raw = lines[-1]
        return json.loads(raw)

    def rpc(self, method: str, params: dict | None = None) -> dict:
        self._req_id += 1
        out = self._post({"jsonrpc": "2.0", "id": self._req_id, "method": method, "params": params or {}})
        if "error" in out:
            raise UEClientError(f"RPC {method} error: {out['error']}")
        return out.get("result", {})

    def notify(self, method: str, params: dict | None = None) -> None:
        self._post({"jsonrpc": "2.0", "method": method, "params": params or {}})

    # -- session -----------------------------------------------------------
    def init(self) -> dict:
        result = self.rpc("initialize", {
            "protocolVersion": "2025-03-26",
            "capabilities": {},
            "clientInfo": {"name": "treebridge-helpers", "version": "0.1.0"},
        })
        try:
            self.notify("notifications/initialized")
        except UEClientError:
            pass  # some builds do not accept the notification; session id is what matters
        return result

    # -- the meta-tool surface ---------------------------------------------
    def call_tool(self, toolset_name: str, tool_name: str, arguments: dict | None = None) -> dict:
        """Dispatch one toolset call through the server's call_tool meta-tool."""
        result = self.rpc("tools/call", {
            "name": "call_tool",
            "arguments": {
                "toolset_name": toolset_name,
                "tool_name": tool_name,
                "arguments": arguments or {},
            },
        })
        return _unwrap_tool_result(result)

    def describe_toolsets(self) -> dict:
        result = self.rpc("tools/call", {"name": "describe_toolsets", "arguments": {}})
        return _unwrap_tool_result(result)

    def describe_tools(self, toolset_name: str) -> dict:
        result = self.rpc("tools/call", {
            "name": "describe_tools",
            "arguments": {"toolset_name": toolset_name},
        })
        return _unwrap_tool_result(result)


def _unwrap_tool_result(result: dict) -> dict:
    """MCP tools/call results carry content blocks; the UE server returns JSON text."""
    if result.get("isError"):
        raise UEClientError(f"tool call errored: {result}")
    content = result.get("content") or []
    texts = [c.get("text", "") for c in content if c.get("type") == "text"]
    if not texts or not any(t.strip() for t in texts):
        raise UEClientError("tool call returned empty content (treated as failure, per registry B2)")
    joined = "\n".join(texts)
    try:
        parsed = json.loads(joined)
        return parsed if isinstance(parsed, dict) else {"value": parsed}
    except json.JSONDecodeError:
        return {"raw_text": joined}
