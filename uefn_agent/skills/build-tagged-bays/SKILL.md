---
name: build-tagged-bays
description: Build a layout from a CSV and check the placed props against the tags used in Verse.
---

# Placing tagged shelves, zones and spawn points

A shelf marker tells Verse where a bay starts and how much space it occupies. A correct tag on a rotated marker can still put the products on the wrong side of the shelf.

## Placement plan

Read the Verse code for the tag names, the reference face and the axes used for length, depth and height. Count the markers in each zone and check which props should appear only once. Record one row per prop using this CSV header.

```csv
label,tag,x,y,z,yaw,sx,sy,sz
```

Check the totals against the game code before making level changes.

## First placement

Ask the developer to place a prop of the right type and add a Verse tag in Details. A new prop can lack `VerseTagMarkupComponent`. Duplicating the tagged instance preserves the component.

1. Build Verse so the tag classes exist. Confirm the first tag loads.
2. Use `duplicate_level_actor` to copy the seed, then `set_actor_transform` to apply the row’s position, yaw and scale.
3. Pass the planned tag to `set_actor_verse_tags`. Use an empty list for an untagged visual.
4. Check the first placement with the developer, including the reference face. Apply the remaining rows and call `save_dirty_packages` once at the end.

## Compare the level with the plan

Run `list_level_actors(label_filter="Bay_", with_tags=True)` for a shelf layout. The filter matches a substring regardless of case. For a strict prefix, also check the start of each returned label. Exclude the seed unless the CSV includes it.

Group by tag and report planned count, actual count and difference. Report unreadable tags separately. Render the CSV as a top-down SVG or HTML plan for review before the in-editor walkthrough.
