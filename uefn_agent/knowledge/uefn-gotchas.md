# UEFN 41.10 development notes

These notes cover the editor and Python 3.11 setup used for this project. Recheck version-specific behavior after an update.

## When an editor command times out

A timeout means the client stopped waiting. The listener can still finish the command. Retrying a duplicate operation at this point can leave two copies of the same prop.

1. Wait for the queue to drain with `uefn_wait_for_idle`.
2. Check the level and the files on disk for the expected change.
3. Repeat only the work that is still missing.

A duplicate asset, save or Blueprint compile took roughly 3–8 seconds in this project. A batch of 12 exceeded the timeout, and the queued work eventually crashed the editor. Keep each heavy operation in its own command. Duplicating a level actor took about 0.1 seconds, so several level edits can share a single save at the end.

## Verse builds and editor limits

Python handles editor work. Gameplay runs in Verse. For publishable changes, stick to properties exposed in the UI and assets visible in the Content Browser.

Use `search_digest` to check the installed build’s API. The relevant files are `Fortnite.digest.verse`, `Verse.digest.verse` and `UnrealEngine.digest.verse`.

This setup can’t start a Verse build or playtest from Python. After changing Verse, ask the developer to build with Ctrl+Shift+B and share any errors. A new `creative_device` also needs to be placed in the level before it runs.

## Missing meshes after a rename

One batch rename caused 56 Verse build errors. Run `check_verse_references` before each rename and review the matches in the project’s `.verse` files.

A prefab can look empty while the generated class under `_Verse/Assets` still has the old name. Rebuild Verse or restart the editor to refresh the wrapper before diagnosing a broken asset.

For reimports, export each diffuse texture as a PNG and read its label. Import order can change and unrelated products can share material names. Match the old and new meshes by label every time.

## Scene Graph prefabs

In 41.10, `create_prefab_from_entities` returned an instance that didn’t persist. `create_asset_component_from_asset_path` returned `None`, and Python couldn’t write the protected class default object properties.

The working approach was to duplicate a known-good template, save the copy, replace the mesh references on disk through the asset tool and reload the package. The editor didn’t check name hashes on load in this build. A “failed to find replacement object” warning occurred even on working clones. Check the actual mesh and components after reload.

Both names must be nonempty ASCII strings with the same byte length. Unreal can store `first_100` as a base name and a number. A literal replacement can then fail to match or leave a component missing. Use names without a numeric suffix or with a leading zero in the suffix, such as `first_099`, `first0100` or `item_0001`.

## Keeping the original mesh path

The asset registry can bring a file back even when `delete_asset` returns true. Check the destination before relying on a delete followed by a rename.

If the goal is to keep existing references, `StaticMeshEditorSubsystem.set_lod_from_static_mesh(old, 0, new, 0, True)` can replace geometry at the old path. Confirm that approach first if the request was to switch to the new assets.

The swap appends a material slot and points sections at it. For a single-material mesh, set the intended material on slot 0, route all sections to that slot, trim `static_materials` to one entry and save.

## Props without Verse tags

A freshly spawned prop can lack `VerseTagMarkupComponent` because it was added to the original instance. Duplicate a tagged prop with `duplicate_actor(src, None, offset)`. The second argument is the world and the third is the offset. Then set the clone’s tags. An empty array clears them for decorative copies.

After a Verse build, tag classes are available at `<mount>/_Verse.<tag_name>`.

## Locked packages and unsaved changes

After startup, loaded packages can block external writes. Use `unreal.EditorLoadingAndSavingUtils.unload_packages(pkgs)` to release the handles. This build lacks `PackageTools.unload_packages`. The editor reloads the packages from disk when needed.

If an experiment damaged only the in-memory copy, `reload_packages` can restore the last saved version. Confirm that discarding unsaved edits is intended first.

## Decisions to confirm

Follow any procedure the developer supplied. Ask before substituting another method or choosing between designs such as Scene Graph entities and classic props. Verify one example together before a batch.
