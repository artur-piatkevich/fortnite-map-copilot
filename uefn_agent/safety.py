"""Check asset names and Verse references before patching a UEFN package."""

from __future__ import annotations

import re
from pathlib import Path


class SafetyViolation(ValueError):
    """A requested operation would corrupt assets or break the Verse build."""


def check_patch_lengths(old: str, new: str) -> None:
    """Require nonempty ASCII names of the same byte length.

    A longer or shorter replacement shifts offsets in the package.
    Non-ASCII names may use UTF-16, which this patcher cannot handle."""
    for label, s in (("old", old), ("new", new)):
        if not s:
            raise SafetyViolation(f"Byte-patch {label} string must not be empty.")
        try:
            s.encode("ascii")
        except UnicodeEncodeError as e:
            raise SafetyViolation(
                f"Byte-patch {label} string {s!r} contains non-ASCII "
                f"characters - only plain-ASCII asset names can be patched."
            ) from e
    if len(old) != len(new):
        raise SafetyViolation(
            f"Byte-patch strings must be the same length: '{old}' "
            f"({len(old)} bytes) vs '{new}' ({len(new)} bytes). Pad the new "
            f"name with leading zeros in its digit run (e.g. first_099, "
            f"FoodPack_001) or pick an equal-length name."
        )


def check_fname_digit_split(name: str, role: str = "target") -> None:
    """Reject numeric suffixes that Unreal may store separately from the name.

    For example, first_100 may be stored as a base name and a number.
    A literal byte search can miss it, or a patched reference can fail to
    load. This check allows zero-prefixed suffixes such as first_099."""
    m = re.search(r"(\d+)$", name)
    if m and not m.group(1).startswith("0"):
        detail = (
            "the byte-patched literal will NOT match and components silently "
            "drop on load"
            if role == "target"
            else "the literal string does not exist in the asset bytes, so "
            "the patch silently changes nothing"
        )
        raise SafetyViolation(
            f"Unsafe patch {role} name '{name}': trailing digit run "
            f"'{m.group(1)}' has no leading zero, so Unreal serializes it as "
            f"base+number and {detail}. Use a leading zero (e.g. "
            f"'{name[:m.start(1)]}0{m.group(1)}') or a non-digit suffix."
        )


def find_verse_references(content_dir: str | Path, name: str) -> list[str]:
    """Find whole-word matches in readable Verse files.

    Return the relative path, line number and a short excerpt for each hit."""
    root = Path(content_dir)
    if not root.is_dir() or not name.strip():
        return []
    # Match a whole asset name so a search for Shelf_01 skips Shelf_010.
    pattern = re.compile(rf"\b{re.escape(name)}\b")
    hits: list[str] = []
    for f in root.rglob("*.verse"):
        try:
            text = f.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for i, line in enumerate(text.splitlines(), 1):
            if pattern.search(line):
                hits.append(f"{f.relative_to(root)}:{i}: {line.strip()[:120]}")
    return hits


def validate_patch(old: str, new: str, content_dir: str | Path | None = None) -> list[str]:
    """Raise SafetyViolation for unsafe swaps and return warnings for Verse references."""
    check_patch_lengths(old, new)
    check_fname_digit_split(new, role="target")
    check_fname_digit_split(old, role="source")
    warnings: list[str] = []
    if content_dir:
        refs = find_verse_references(content_dir, old)
        if refs:
            warnings.append(
                f"'{old}' is referenced in {len(refs)} Verse location(s) - "
                "these must be updated or the next Verse build fails:\n"
                + "\n".join(refs[:20])
            )
    return warnings
