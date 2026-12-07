# In-editor listener

These two files go into the UEFN project's `Content/Python/` folder - run
`uefn-agent --project "C:\path\to\MyProject" --install-listener` to do it
for you:

- `uefn_listener.py` - HTTP server running inside the UEFN editor's embedded
  Python. Serves on 127.0.0.1:8765 (falls back through 8770), marshals all
  `unreal.*` calls onto the editor main thread, and exposes ~29 commands
  including the `execute_python` escape hatch. Binds localhost only.
- `init_unreal.py` - auto-starts the listener whenever the project opens
  (UEFN's Python plugin runs this file automatically).

The listener in `uefn_listener.py` and part of the startup code in
`init_unreal.py` come from [KirChuvakov’s uefn-mcp-server](https://github.com/KirChuvakov/uefn-mcp-server)
([MIT license](../../LICENSE), copyright 2025 KirChuvakov). This version raises
`HTTP_TIMEOUT_SEC` from 30 to 180 seconds for longer editor operations.

Requirements: UEFN 40.00+ with **Python Editor Scripting** enabled in
Project Settings. Reopen the project after installing; the Output Log shows
`[MCP] Listener running on http://127.0.0.1:8765` on success.

Operational notes:
- Never hot-swap `uefn_listener.py` through its own `execute_python` - that
  kills the server mid-request. Edit on disk, then restart UEFN.
- Queued commands keep executing after a client-side timeout; clients must
  poll `status` (queue_size) before retrying mutations.
