# UEFN listener

Follow the [quick start](../../README.md#quick-start) to install the two scripts in `Content/Python/`. The installer backs up a differing script to `.py.bak` before replacing it.

## Check startup

When the project opens, `init_unreal.py` starts `uefn_listener.py`. Look for a line like this in the UEFN Output Log.

```text
[MCP] Listener running on http://127.0.0.1:8765
```

The listener binds to localhost and tries ports 8765 through 8770. It runs Unreal API calls on the editor’s main thread and supports Python execution through `execute_python`.

## Timeouts and restarts

A client timeout can leave a command running. Wait for `status` to report a `queue_size` of zero and check what changed before retrying. Otherwise, a second request could duplicate an edit.

To update the listener, edit the file on disk and restart UEFN. Replacing the running script through its own `execute_python` command interrupts the request.

## Source

The listener in `uefn_listener.py` and part of the startup code in
`init_unreal.py` come from [KirChuvakov’s uefn-mcp-server](https://github.com/KirChuvakov/uefn-mcp-server)
([MIT license](../../LICENSE), copyright 2025 KirChuvakov). This version raises
`HTTP_TIMEOUT_SEC` from 30 to 180 seconds for longer editor operations.
