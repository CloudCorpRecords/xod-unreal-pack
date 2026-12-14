# treebridge-helpers

Verified Python helpers for driving Unreal Editor (5.9) through its built-in MCP
server. This is the packaged form of the helper library seeded on the TreeWorld
proving ground as `p9_lib.py` + `mcp.py` (upstream registry entries **B1/B2** in
`../registry/TOOLS-REGISTRY.md`).

**The contract:** every helper reads back and asserts. A helper that cannot
verify its work raises `UEClientError` instead of returning a plausible-looking
empty result — silent success is the dominant agent failure mode in this stack.

## Contents

| Module | What it is | Registry |
|---|---|---|
| `client.py` | Raw JSON-RPC client for the editor MCP server: `initialize` handshake, `call_tool` meta-tool dispatch, `describe_toolsets`/`describe_tools` discovery. Empty content = failure. | B2 |
| `editor.py` | `call()` toolset dispatch, `run_py()` in-editor Python with JSON result parsing (last-expression contract, no `time.sleep` inside), `capture()` viewport capture with byte-count semantics. Python-tool discovery, never hardcoded. | B1, H4, G4 |
| `verify.py` | `verify_actor_grounded` (trace-grounded placement check, D1), `census_actors` (loaded-actor census with the D10 caveat), `compile_log_scan` (the L6 zero-"Failed to compile" rule), `find_latest_editor_log`, `heightmap_census` (D8 cliff census for generated terrain). | D1, D8, D10, L6 |

## Usage

```python
from treebridge_helpers import UEClient, Editor
from treebridge_helpers.verify import verify_actor_grounded, compile_log_scan

client = UEClient("http://127.0.0.1:8123/mcp")  # the editor's MCP endpoint
client.init()
editor = Editor(client)

print(verify_actor_grounded(editor, "P8_NPC_Street_Civ"))
print(compile_log_scan("C:/path/to/project/Saved/Logs/TreeWorld.log"))
```

## Sync gap (honest)

The original `p9_lib.py` / `mcp.py` live only on the proving-ground machine
(`C:\Users\cloud\tree-ue\`). This package is a clean-room rebuild from the
behavior recorded in the registry; snippets are marked with the registry entry
that proves the route. Diffing this package against the originals — and
confirming exact in-editor symbol names — is an open sync item tracked in
`../docs/SYNC-GAPS.md`. Nothing here is claimed live-verified beyond what the
registry records.
