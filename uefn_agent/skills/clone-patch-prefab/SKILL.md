---
name: clone-patch-prefab
description: Create Scene Graph prefabs from a working template and check that each copy uses the intended mesh.
---

# One prefab per mesh

In UEFN 41.10 a prefab could appear in the editor and disappear after a reload. This workflow starts with a saved template that already works.

## Prepare the template

Have the developer create one entity, add a `mesh_component`, select the mesh and save. Check that the mesh survives a reload.

Both mesh names must be nonempty ASCII strings of equal byte length. The validator accepts `item_001` and `item_099`. It rejects `item_100` because Unreal can store the numeric suffix separately. Check Verse references before renaming a mesh and rebuild Verse after any rename.

## Try one copy

Example arguments for `clone_and_patch_asset` with a new destination path follow.

```json
{
  "template_path": "/Proj/Entities/ItemA",
  "dest_path": "/Proj/Entities/ItemB",
  "string_swaps": {"item_001": "item_002"}
}
```

One swap replaces every matching reference in the copy. The original template typically had four. Check `occurrences_patched` and `warnings` even when `created` is true. A count of zero means the old name was never found. Stop and check the template before continuing. If a write fails, check `orphaned_asset` for a copy left on disk before retrying.

## Confirm the result

- Check the destination folder with `list_assets`. Verify that the saved file contains the new mesh name and no remaining copies of the old one.
- Ask the developer to open the first clone and confirm the mesh is visible. If a component is missing, check both numeric suffixes and the last Verse build.
- Once confirmed, run one call per request with about 300 ms between calls. Saving and compiling took roughly 7–16 seconds per prefab. Repeat the file checks for each copy and inspect a sample in the editor.
