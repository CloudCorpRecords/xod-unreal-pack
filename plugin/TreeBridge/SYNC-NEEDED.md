# TreeBridge plugin — SOURCE SYNC NEEDED

**Status: the C++ source is NOT in this repo yet.** It exists in exactly one
place: the TreeWorld project on the proving-ground machine (Razer):

```
<Machine>/Documents/Unreal Projects/TreeWorld/Plugins/TreeBridge/
```

This staging folder intentionally contains no invented C++. The two proven
verbs (`SafeAddVariable` — registry A1, `AddComponent` — registry A2) were
built and proven from that source (Pass 9 spike; Pass 11 verb 2, RunUAT
BuildPlugin, BUILD SUCCESSFUL). Rewriting them here from memory would produce
code that *looks* like the proven plugin and isn't. The game lane (which owns
the Razer) performs this copy; see `docs/SYNC-GAPS.md` item G1.

## Expected tree after sync (per BRIDGE-PLUGIN-SPEC.md §d)

```
plugin/TreeBridge/
  TreeBridge.uplugin
  Source/TreeBridge/
    TreeBridge.Build.cs
    Public/   (module header, TreeBridgeLibrary.h, verb declarations)
    Private/  (module cpp, verb implementations incl. the PC_Float guard)
  Content/    (empty at v1)
```

## Copy checklist for whoever runs the sync

1. Copy the plugin folder from the TreeWorld project **excluding** `Binaries/`
   and `Intermediate/` (build outputs; rebuilt by consumers via A4's route).
2. Confirm `TreeBridge.uplugin`'s module type is Editor and the plugin loads
   in a scratch 5.9 project (the spec's Tests/ step).
3. Record in `docs/SYNC-GAPS.md`: source machine path, copy date, and the
   editor-verified Python symbol names exposed by `unreal.TreeBridgeLibrary`
   (the MCP server needs the exact name for verb 1 — item G2).
4. Bump the pack version (minor) + CHANGELOG entry per
   `docs/ITERATION-PROTOCOL.md`.

## Non-negotiables that must survive the copy

- The `SafeAddVariable` guard: a `PC_Real` pin needs subcategory `PC_Float`
  (or `PC_Double`); `PC_Real` + `NAME_None` checkf-crashes the Kismet
  compiler (`KismetCompilerMisc.cpp:1432`). The verb refuses malformed pins
  with a clean error *before* compiling (registry A1).
- `AddComponent`'s in-verb spawn test: the verb returns success only when the
  new component **constructs** in a spawned instance (registry A2). Known
  wart to fix during/after sync: the duplicate-name guard path returns None
  to Python instead of the `(false, report)` tuple.
- Every verb asserts and reads back; a verb that cannot verify returns an
  error, never a silent success. That contract is the product.
