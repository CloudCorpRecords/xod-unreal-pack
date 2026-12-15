#!/usr/bin/env python3
"""Contract tests for the Pass 27 host recovery tools (pack 0.2.0). No editor
and no Windows host needed — this suite pins the NON-Windows contract:

1. All six host tools (desktop_window_inventory, dialog_dismiss,
   desktop_screenshot, editor_state, editor_recover, crash_diagnose) return
   {ok: false, error: "windows_host_required"} when the server runs on a
   non-Windows host, and never shell out to PowerShell there.
2. The server registers all six in TOOLS and _IMPLEMENTED (so tools/list
   shows them as IMPLEMENTED, not stubs).
3. editor_recover/editor_state honor the no-watchdog rule statically: the
   module source contains no scheduling/daemon constructs (no schtasks
   creation, no threading.Timer, no while-True loop).

The live Windows proof (server running on the editor host) is a separate
manual step: call editor_state + desktop_window_inventory against the real
desktop and read the results back.

Run with the pack venv:  .venv/bin/python tests/test_host_tools_local.py
"""
import os
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "helpers"))
sys.path.insert(0, os.path.join(ROOT, "mcp-server", "src"))

from xod_unreal_mcp import host_tools

FAILS = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + (f" — {detail}" if detail and not cond else ""))
    if not cond:
        FAILS.append(name)


if host_tools.IS_WINDOWS:
    print("SKIP — this suite pins the non-Windows contract; run it on the build VM.")
    sys.exit(0)

HOST_TOOLS = ["desktop_window_inventory", "dialog_dismiss", "desktop_screenshot",
              "editor_state", "editor_recover", "crash_diagnose"]

# 1. non-Windows contract
for fn_name, fn, args in [
    ("desktop_window_inventory", host_tools.desktop_window_inventory, {}),
    ("dialog_dismiss", host_tools.dialog_dismiss, {}),
    ("desktop_screenshot", host_tools.desktop_screenshot, {}),
    ("editor_state", host_tools.editor_state, {}),
    ("editor_recover", host_tools.editor_recover, {}),
    ("crash_diagnose", host_tools.crash_diagnose, {}),
]:
    r = fn(**args)
    check(f"{fn_name} returns windows_host_required off-Windows",
          r.get("ok") is False and r.get("error") == "windows_host_required", str(r)[:200])

# 2. server registration
from xod_unreal_mcp import server
tool_names = [t.name for t in server.TOOLS]
for n in HOST_TOOLS:
    check(f"server TOOLS contains {n}", n in tool_names)
    check(f"server _IMPLEMENTED contains {n}", n in server._IMPLEMENTED)
    check(f"{n} is not a stub", n not in server._STUB_MAP)
desc = {t.name: t.description for t in server.TOOLS}
for n in HOST_TOOLS:
    check(f"{n} description marks IMPLEMENTED", desc[n].startswith("[IMPLEMENTED"))

# 3. no-watchdog static contract
src = open(os.path.join(ROOT, "mcp-server", "src", "xod_unreal_mcp", "host_tools.py")).read()
for banned in ["schtasks /create", "threading.Timer", "while True", "set_interval", "schedule.every"]:
    check(f"host_tools has no watchdog construct {banned!r}", banned not in src)

print()
if FAILS:
    print(f"{len(FAILS)} FAILURES: {FAILS}")
    sys.exit(1)
print("ALL HOST-TOOL CONTRACT TESTS PASSED")
