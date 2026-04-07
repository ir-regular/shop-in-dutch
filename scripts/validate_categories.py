#!/usr/bin/env python3
"""Validate category JSON files in data/categories/.

Checks:
  - Valid JSON with required top-level keys
  - At least MIN_ITEMS items per category
  - Every item has the required fields
  - No duplicate items (by english name) within a category
  - Uncountable nouns (english == english_plural) should have a unit

Exit code 1 if any errors found; 0 otherwise (warnings alone don't fail).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

MIN_ITEMS = 10

REQUIRED_TOP_LEVEL_KEYS = {"category", "display_name", "items"}
REQUIRED_ITEM_KEYS = {
    "english",
    "english_plural",
    "dutch",
    "dutch_plural",
    "unit_english",
    "unit_english_plural",
    "unit_dutch",
    "unit_dutch_plural",
}


def validate_file(path: Path) -> tuple[list[str], list[str]]:
    """Validate a single category JSON file.

    Returns (errors, warnings).
    """
    errors: list[str] = []
    warnings: list[str] = []

    # Parse JSON
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        errors.append(f"invalid JSON: {exc}")
        return errors, warnings

    # Top-level structure
    if not isinstance(data, dict):
        errors.append("top-level value must be an object")
        return errors, warnings

    missing_top = REQUIRED_TOP_LEVEL_KEYS - data.keys()
    if missing_top:
        errors.append(f"missing top-level keys: {sorted(missing_top)}")
        return errors, warnings

    items = data["items"]
    if not isinstance(items, list):
        errors.append("'items' must be a list")
        return errors, warnings

    # Category filename should match the category field
    expected_category = path.stem
    if data["category"] != expected_category:
        warnings.append(
            f"'category' is {data['category']!r} but filename implies "
            f"{expected_category!r}"
        )

    # Minimum item count
    if len(items) < MIN_ITEMS:
        errors.append(f"only {len(items)} item(s), need at least {MIN_ITEMS}")

    # Per-item checks
    seen_english: dict[str, int] = {}
    for i, item in enumerate(items, 1):
        prefix = f"item {i}"

        if not isinstance(item, dict):
            errors.append(f"{prefix}: must be an object")
            continue

        missing_keys = REQUIRED_ITEM_KEYS - item.keys()
        if missing_keys:
            errors.append(f"{prefix}: missing keys: {sorted(missing_keys)}")
            continue

        name = item["english"]
        prefix = f"item {i} ({name!r})"

        # Blank strings
        for key in ("english", "english_plural", "dutch", "dutch_plural"):
            val = item[key]
            if not isinstance(val, str) or not val.strip():
                errors.append(f"{prefix}: '{key}' must be a non-empty string")

        # Unit fields must be either all-null or all-non-null
        unit_fields = [
            "unit_english",
            "unit_english_plural",
            "unit_dutch",
            "unit_dutch_plural",
        ]
        unit_values = [item[k] for k in unit_fields]
        nulls = [v is None for v in unit_values]
        if any(nulls) and not all(nulls):
            non_null = [k for k in unit_fields if item[k] is not None]
            null = [k for k in unit_fields if item[k] is None]
            errors.append(
                f"{prefix}: unit fields partially set — "
                f"set: {non_null}, null: {null}"
            )

        # Duplicate check
        if name in seen_english:
            errors.append(
                f"{prefix}: duplicate english name (first at item {seen_english[name]})"
            )
        else:
            seen_english[name] = i

        # Uncountable noun without unit
        is_uncountable = (
            isinstance(item.get("english"), str)
            and isinstance(item.get("english_plural"), str)
            and item["english"] == item["english_plural"]
        )
        has_unit = item.get("unit_english") is not None
        if is_uncountable and not has_unit:
            errors.append(
                f"{prefix}: uncountable noun without a unit — "
                f"add one (e.g. bottle, pack, pot)"
            )

    return errors, warnings


def main(argv: list[str] | None = None) -> int:
    data_dir = Path(__file__).resolve().parent.parent / "data" / "categories"

    if argv:
        paths = [Path(a) for a in argv]
    else:
        paths = sorted(data_dir.glob("*.json"))

    if not paths:
        print("No category files found!", file=sys.stderr)
        return 1

    total_errors = 0
    total_warnings = 0

    for path in paths:
        errors, warnings = validate_file(path)
        total_errors += len(errors)
        total_warnings += len(warnings)

        if errors or warnings:
            print(f"\n{path.name}:")
            for msg in errors:
                print(f"  ERROR: {msg}")
            for msg in warnings:
                print(f"  WARN:  {msg}")

    # Cross-file: duplicate category / display_name
    seen_category: dict[str, str] = {}
    seen_display: dict[str, str] = {}
    for path in paths:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            continue
        cat = data.get("category")
        display = data.get("display_name")
        if cat is not None:
            if cat in seen_category:
                total_errors += 1
                print(
                    f"\nERROR: duplicate category {cat!r} "
                    f"in {path.name} and {seen_category[cat]}"
                )
            else:
                seen_category[cat] = path.name
        if display is not None:
            if display in seen_display:
                total_errors += 1
                print(
                    f"\nERROR: duplicate display_name {display!r} "
                    f"in {path.name} and {seen_display[display]}"
                )
            else:
                seen_display[display] = path.name

    # Summary
    print()
    print(
        f"Checked {len(paths)} file(s): "
        f"{total_errors} error(s), {total_warnings} warning(s)"
    )

    return 1 if total_errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
