# Sync gaps — what this pack still needs from the proving ground

Honest list, v0.1.0. Each gap names what is missing, where the real thing
lives, and who can close it. Nothing here is papered over in the pack: where
a gap touches shipped code, the code says so at the point of use.

| # | Gap | Where the real thing lives | Closes it |
|---|---|---|---|
| G1 | **TreeBridge C++ source is not in this repo.** `plugin/TreeBridge/` contains only SYNC-NEEDED.md. The MCP server's two implemented verbs call the plugin in the editor; without the synced source, consumers cannot build the plugin. | Razer: `<TreeWorld>/Plugins/TreeBridge/` | Game lane (owns the Razer) — copy per plugin/TreeBridge/SYNC-NEEDED.md checklist |
| G2 | **Verb 1's exact Python symbol is unconfirmed.** The MCP server calls `unreal.TreeBridgeLibrary.safe_add_variable` (constant `TB_ADD_VARIABLE_FN` in server.py). Verb 2's symbol (`add_component_to_blueprint`) is recorded verbatim in registry A2; verb 1's is not recorded anywhere in the registry/spec text. | Plugin source (G1) / a one-line probe in a live editor | Game lane, with G1 |
| G3 | **Helper library is a clean-room rebuild.** `helpers/treebridge_helpers/` is rebuilt from registry-recorded behavior (B1/B2/D1/D8/D10/L6). The originals (`p9_lib.py`, `mcp.py`) may differ in details — e.g. the exact argument key the build's Python-execution tool expects, and the CaptureEditorImage argument shape. Snippets are marked with their registry provenance; none are claimed live-verified in this lane. | Razer: `C:\Users\cloud\tree-ue\p9_lib.py`, `mcp.py` | Game lane — diff + correct; corrections flow through the iteration protocol |
| G4 | **No live-editor test was possible in this lane.** The MCP server starts, lists 20 tools, and honors the ok-contract (tests/smoke_mcp.py, run 2026-12-13). Editor-backed tools were exercised only to the `editor_unreachable` path. First live run against a real editor + plugin is a proving-ground task. | A machine running UE 5.9 + TreeBridge | Game lane / first consumer |
| G5 | **Spec/registry drift in BRIDGE-PLUGIN-SPEC.md.** The spec (v0.1, Pass 9) still marks SafeAddVariable `[SPIKE]` and its spike record says AddComponent was "not attempted"; the registry records both PROVEN (A1 Pass 9; A2 Pass 11). The pack follows the registry (the newer record). The spec should be revved to v0.2 by its owner. | `~/workspace/unreal-agent-fork/BRIDGE-PLUGIN-SPEC.md` | Game lane (spec owner) |
| G6 | **Registry A3 is stale in one line.** A3's proof field says "the verbs themselves are unbuilt except A1" — A2 was built and proven in Pass 11 (its own entry says so). A3 also lists build order "AddComponent next", already done. Flagged for the game lane; the pack does not silently edit the upstream registry. | TOOLS-REGISTRY.md entry A3 | Game lane |
| G7 | **Registry id collisions: K3, K4, K5 each name two different entries** (the original known-limits set, and a second Pass 13 set covering UMG traps / canvas slots / widget DSL). `tools/sync_registry.py` flags them via `duplicate_id` in registry.json. Renumbering (e.g. the Pass 13 set → L9–L11) is an upstream decision — citations in pass records reference the current ids. | TOOLS-REGISTRY.md | Game lane |

## Registry/spec staleness found while packaging (reported, not fixed)

Per the lane rules, the game lane owns the registry; these are listed here
for it to action: **G5, G6, G7** above. Everything else in the registry that
the pack relied on checked out against the ledger record (statuses,
proof paths, and the L4→L6 supersession are all internally consistent).
