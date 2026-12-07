# Fortnite Map Copilot

This Python tool connects Claude to Unreal Editor for Fortnite (UEFN). It can write Verse, inspect a level and edit props. On a store map with 87 shelf bays and 128 products, for example, one request can list the Verse tags on every shelf.

## Quick start

Use Python 3.10+ and a UEFN project with Python Editor Scripting available (UEFN 40.00+). The CLI uses an existing Claude Code login or an `ANTHROPIC_API_KEY`.

From the repository root, set the path to the folder containing `Content` and install the listener once per project.

```powershell
$project = "C:\path\to\MyUefnProject"
python -m pip install -e .
uefn-agent --project "$project" --install-listener
```

Enable **Python Editor Scripting** in Project Settings, reopen the project and check the [listener’s startup message](uefn_agent/listener/README.md). In the same PowerShell window, try a read-only request.

```powershell
uefn-agent --project "$project" "List the Verse tags on actors whose labels start with Bay_"
```

Omit the quoted request for an interactive session. If PowerShell can’t find `uefn-agent`, use `python -m uefn_agent.cli` in its place.

## Commands and permissions

The [CLI](uefn_agent/cli.py) starts the [MCP server](uefn_agent/mcp_server.py). The [bridge](uefn_agent/bridge.py) sends requests over local HTTP to the listener, which runs editor operations on the main thread.

The CLI allows the editor tools below to run without a prompt, including changes to assets. The exception is `uefn_execute_python`, which asks for approval by default. The CLI blocks direct text edits to editor-owned binaries.

| Flag | Purpose |
|---|---|
| `--project PATH` | Required project root containing `Content` |
| `--install-listener` | Copy the listener into the project and exit |
| `--mount /Name` | Override the content mount, which defaults to the project folder name prefixed by `/` |
| `--digest-dir PATH` | Override digest discovery under `%LOCALAPPDATA%\UnrealEditorFortnite` |
| `--model NAME` | Override the default model |
| `--max-turns N` | Limit turns per request |
| `--use-project-settings` | Load `.claude` settings and `CLAUDE.md` from a trusted project. Its permission rules can change approval prompts. |

## Editor tools

| Task | Tools |
|---|---|
| Check the connection or wait for queued work | `uefn_status`, `uefn_wait_for_idle` |
| Find and copy props | `list_level_actors`, `duplicate_level_actor` |
| Move, rotate, scale or tag props | `set_actor_transform`, `set_actor_verse_tags` |
| Find assets and check references before a rename | `list_assets`, `check_verse_references`, `rename_asset` |
| Copy a prefab with [validated](uefn_agent/safety.py) name replacements | `clone_and_patch_asset` |
| Export a texture for inspection | `export_texture_png` |
| Save changes or release file handles | `save_dirty_packages`, `unload_packages` |
| Look up a Verse API in the installed build | `search_digest` |
| Run Python inside the editor | `uefn_execute_python` |

## Workflows and limits

The CLI loads these workflows at startup, even with project settings disabled.

- [Place tagged props](uefn_agent/skills/build-tagged-bays/SKILL.md) and compare the level with a CSV plan.
- [Clone a prefab](uefn_agent/skills/clone-patch-prefab/SKILL.md) and check how many mesh references changed.
- [Replace a mesh pack](uefn_agent/skills/swap-mesh-pack/SKILL.md) while keeping the original materials.

Build Verse in UEFN with Ctrl+Shift+B and start playtests manually. Prefab patching was tested on 41.10 and needs checking after editor updates. Allow roughly 7–16 seconds per prefab and run one heavy operation per call.

## Connect another MCP client

Use `uefn-agent-mcp` or the equivalent configuration below. Replace the example paths and mount with your own. A direct MCP connection uses the client’s permissions and skips the CLI’s prompt and hooks.

```json
{
  "mcpServers": {
    "uefn": {
      "command": "python",
      "args": ["-m", "uefn_agent.mcp_server"],
      "env": {
        "UEFN_CONTENT_DIR": "C:\\path\\to\\MyUefnProject\\Content",
        "UEFN_PROJECT_MOUNT": "/MyUefnProject",
        "UEFN_DIGEST_DIR": "C:\\Users\\<you>\\AppData\\Local\\UnrealEditorFortnite\\Saved\\VerseProject\\MyUefnProject"
      }
    }
  }
}
```

## Credit and license

The listener and part of its startup code come from [KirChuvakov’s uefn-mcp-server](https://github.com/KirChuvakov/uefn-mcp-server). See the [listener notes](uefn_agent/listener/README.md) for the timeout change and [LICENSE](LICENSE) for both MIT copyright notices.
