"""Editor facade (registry entry B1): toolset calls, in-editor Python, captures.

Contracts baked in from hard lessons:
- `run_py` parses the editor Python result as JSON and surfaces raw text on
  failure instead of swallowing it (B1).
- In-editor Python returns ONLY the last top-level expression's value, and
  `time.sleep` is banned inside it (registry H4) — snippets must end with a
  bare `json.dumps(...)` expression, and polling happens out here.
- `capture` returns the written byte count; a capture with no file is an error.
"""
from __future__ import annotations

import json

from .client import UEClient, UEClientError


class Editor:
    def __init__(self, client: UEClient):
        self.client = client
        self._python_tool: tuple[str, str] | None = None  # (toolset_name, tool_name)

    def call(self, toolset: str, tool: str, args: dict | None = None) -> dict:
        """One MCP toolset call (B1's `call`)."""
        return self.client.call_tool(toolset, tool, args or {})

    # -- in-editor Python ----------------------------------------------------
    def _discover_python_tool(self) -> tuple[str, str]:
        """Find the build's Python-execution tool by discovery, never by assumption (B2)."""
        if self._python_tool:
            return self._python_tool
        toolsets = self.client.describe_toolsets()
        names: list[str] = []
        raw = json.dumps(toolsets)
        # describe output shapes vary per build; pull candidate toolset names from text.
        for chunk in raw.replace('"', " ").split():
            if "ython" in chunk and "." in chunk:
                names.append(chunk.strip(","))
        for ts in dict.fromkeys(names):
            try:
                tools = self.client.describe_tools(ts)
            except UEClientError:
                continue
            for t in tools.get("tools", []) if isinstance(tools, dict) else []:
                name = t.get("name", "") if isinstance(t, dict) else ""
                if "execute" in name.lower() and "python" in name.lower():
                    self._python_tool = (ts, name)
                    return self._python_tool
                if name.lower() in ("executepython", "execute_python", "runpython"):
                    self._python_tool = (ts, name)
                    return self._python_tool
        raise UEClientError(
            "could not discover a Python-execution tool on this editor build; "
            "run describe_toolsets() and pass the toolset/tool explicitly"
        )

    def run_py(self, code: str, python_tool: tuple[str, str] | None = None) -> dict:
        """Run Python inside the editor; return the parsed JSON result (B1's `run_py`).

        `code` must end with a bare top-level `json.dumps(...)` expression —
        that value is the only thing the editor returns (H4).
        """
        toolset, tool = python_tool or self._discover_python_tool()
        result = self.client.call_tool(toolset, tool, {"code": code})
        if "value" in result:
            v = result["value"]
            if isinstance(v, str):
                try:
                    return json.loads(v)
                except json.JSONDecodeError:
                    return {"raw_text": v}
            return {"value": v}
        if "raw_text" in result:
            try:
                return json.loads(result["raw_text"])
            except json.JSONDecodeError:
                pass
        return result

    # -- captures --------------------------------------------------------------
    def capture(self, path: str) -> dict:
        """Save the editor viewport image to `path`; returns {saved, bytes} (B1's `capture`).

        Route: EditorToolset.EditorAppToolset.CaptureEditorImage — the agent's own
        camera inside the editor, independent of the user's viewport. NOTE
        (registry G4): this photographs whatever window covers the viewport, and
        SceneCapture2D has a one-frame lag + renders foliage near-black; use for
        placement proof, not color verdicts.
        """
        result = self.call(
            "EditorToolset.EditorAppToolset",
            "CaptureEditorImage",
            {"outputPath": path},
        )
        return result
