# Changelog — Xod Unreal Pack

All notable changes, keyed by registry id where applicable. Versions follow
semver at pack level (rules: docs/ITERATION-PROTOCOL.md). Consumers diff the
track via VERSION + registry/registry.json + this file (contract:
docs/XOD-INTEGRATION.md).

## [0.1.0] — 2026-12-13

Initial packaging from the TreeWorld proving ground (passes 1–13).

### Added
- **MCP server** (`mcp-server/`, `xod-unreal-mcp`): 20 tools under the
  ok-contract. Implemented: `treebridge_add_variable` (verb 1, A1),
  `treebridge_add_component` (verb 2, A2), `verify_actor_grounded` (D1),
  `census_actors` (D10-aware), `scan_compile_log` (L6), 
  `describe_editor_toolsets` (B2). Stubbed with spec signatures: verbs 3–15
  (A3) + `treebridge_spawn_actor` (spec wall 6).
- **Helper library** (`helpers/`, `treebridge-helpers`): raw editor-MCP
  client (B2), editor facade (B1/H4), verification helpers (D1, D8, D10, L6).
  Clean-room rebuild from registry-recorded behavior — see docs/SYNC-GAPS.md G3.
- **Recipes** (`recipes/`): Blueprint DSL cheat-sheet (C1–C6 + UMG traps),
  placement/physics/streaming (D1–D6, D10, D11, B3, B4), characters
  (B5–B7, L1–L3, L7, L8), world systems (F1, J1, L5), PCG + terrain
  (G1–G3, D7–D9, D12), verification + filming (H1–H4, E1, E2, G4).
- **Registry track**: `registry/TOOLS-REGISTRY.md` mirrored from upstream;
  `registry/registry.json` generated (63 entries: 61 PROVEN, 1 DESIGNED,
  1 SUPERSEDED; duplicate ids K3/K4/K5 flagged, see SYNC-GAPS G7);
  `tools/sync_registry.py` is the generator.
- **Driver Crash Companion** (`driver-crash-companion/`): diagnostics,
  mitigation checklist, recovery runbook for the NVIDIA 617.42 editor-crash
  family. Separate from the tool code; no fix claimed.
- **Docs**: pack design + iteration protocol + Xod integration spec
  (including the update-feed contract and the gap-log rule).
- **Plugin staging** (`plugin/TreeBridge/`): SYNC-NEEDED.md only — the C++
  source still lives on the proving-ground machine (SYNC-GAPS G1).

### Known limitations at this version
- No live-editor end-to-end test of editor-backed tools yet (SYNC-GAPS G4);
  smoke tests cover startup, tool listing, and the ok-contract including
  the editor-unreachable path.
- Verb 1's in-editor Python symbol is unconfirmed (SYNC-GAPS G2).
