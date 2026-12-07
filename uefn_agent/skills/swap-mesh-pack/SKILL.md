---
name: swap-mesh-pack
description: Match reimported meshes by texture, preserve their materials and update the prefab and Verse references.
---

# Replacing a mesh pack

A reimport can change the order of the meshes. Two different products can also share a material name. Match each product by the label on its diffuse texture before changing the project.

## Review the matches

Export each new diffuse texture with `export_texture_png` and read the label in the PNG. Show the developer a table with the product, old mesh, new mesh and material to keep. Resolve missing or ambiguous matches before making any edits. Verify one complete example together before processing the rest.

## Preserve the material

For each single-material product, assign the old material to the new mesh’s slot 0 using `material_interface`. Point all sections to slot 0, reduce `static_materials` to that slot and save. The Verse identification and tint logic relies on these material names.

Keep the old Materials and Textures folders. The replacement meshes can still reference both.

## Update the prefabs

For an existing prefab, a direct reference swap requires equal-length ASCII names with safe numeric suffixes. Unload, patch and reload only through an approved asset workflow. The bundled `clone_and_patch_asset` tool creates a copy and needs a new destination. Never use the existing prefab as its own destination.

If the names are incompatible, start from a working template wired to a new-pack mesh. Check the replacement names against that template before cloning. If the request specifies new assets, ask before substituting a geometry swap at the old path.

## Check the game code

Extend `MeshIdentify` and `GhostTint` or their project equivalents for the new mesh classes. Ask the developer to build Verse, fix any reported errors and check that the sample product still displays the expected material and tint.
