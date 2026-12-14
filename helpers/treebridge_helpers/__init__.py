"""treebridge_helpers — verified Python helpers for driving Unreal Editor via its MCP server.

Clean-room packaging of the helper library seeded as `p9_lib.py` / `mcp.py` on the
TreeWorld proving ground (registry entries B1/B2 in TOOLS-REGISTRY.md). Every helper
reads back and asserts: the dominant agent failure mode in this stack is silent
success, so a helper that cannot verify its work raises instead of returning a shrug.

SYNC GAP: the original p9_lib.py / mcp.py live only on the Razer
(C:\\Users\\cloud\\tree-ue\\). This package is rebuilt from the behavior recorded in
the registry; a diff against the originals is an open sync item (see docs/SYNC-GAPS.md).
"""

from .client import UEClient, UEClientError
from .editor import Editor
from .verify import compile_log_scan, find_latest_editor_log, heightmap_census

__all__ = [
    "UEClient",
    "UEClientError",
    "Editor",
    "compile_log_scan",
    "find_latest_editor_log",
    "heightmap_census",
]

__version__ = "0.1.0"
