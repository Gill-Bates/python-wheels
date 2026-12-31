#!/usr/bin/env python3
#
# tools/update_readme.py
# Copyright (C) 2026 Gill-Bates http://github.com/Gill-Bates
#

"""Render the available packages table in README.md from inventory.json.

Only the content between <!-- PACKAGES:START --> and <!-- PACKAGES:END --> is replaced,
using the retained wheel set (latest 5 versions per package).
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
from urllib.parse import quote

from tools import generate_index, retention

ROOT = pathlib.Path(__file__).resolve().parent.parent
INDEX_URL = "https://gill-bates.github.io/python-wheels/simple"
START_MARKER = "<!-- PACKAGES:START -->"
END_MARKER = "<!-- PACKAGES:END -->"


def _badge_segment(text: str) -> str:
    return quote(text.replace("-", "--").replace("_", "__"), safe="")


def _cell(text: str) -> str:
    return text.replace("|", r"\|").replace("\n", " ").strip() or "—"


def render_table(inventory: list[dict[str, object]]) -> str:
    """Render a compact 3-column Markdown table: Name | Version | Purpose."""
    kept, _ = retention.partition_inventory(inventory)
    if not kept:
        return "_No packages published yet._"

    packages: dict[str, dict[tuple[int, int, int], tuple[str, str]]] = {}
    for item in kept:
        name = generate_index.normalize(item.get("name"))
        filename = str(item["filename"])
        match = generate_index.RELEASE_WHEEL.fullmatch(filename)
        if match is None:
            raise ValueError(f"unsupported wheel filename: {filename!r}")
        version = match["version"]
        key = retention.version_key(version)
        raw_summary = item.get("summary")
        summary = raw_summary if isinstance(raw_summary, str) else ""
        packages.setdefault(name, {})[key] = (version, summary)

    lines = [
        "| Name | Version | Purpose |",
        "| --- | --- | --- |",
    ]
    for name in sorted(packages):
        latest_key = max(packages[name])
        latest_version, summary = packages[name][latest_key]
        badge_ver = _badge_segment(f"v{latest_version}")
        badge = f"![v{latest_version}](https://img.shields.io/badge/{badge_ver}-168B75?style=flat-square)"
        purpose = _cell(summary)
        lines.append(f"| [`{name}`]({INDEX_URL}/{name}/) | {badge} | {purpose} |")
    return "\n".join(lines)


def update_readme(
    readme_path: pathlib.Path, inventory: list[dict[str, object]]
) -> bool:
    """Update the package table block in `readme_path`; return True when content changed."""
    content = readme_path.read_text(encoding="utf-8")
    start = content.find(START_MARKER)
    end = content.find(END_MARKER)
    if start == -1 or end == -1 or end < start:
        raise ValueError(f"README must contain {START_MARKER} before {END_MARKER}")
    replacement = f"{START_MARKER}\n{render_table(inventory)}\n{END_MARKER}"
    updated = content[:start] + replacement + content[end + len(END_MARKER) :]
    if updated == content:
        return False
    readme_path.write_text(updated, encoding="utf-8")
    return True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--inventory", type=pathlib.Path, default=ROOT / "inventory.json"
    )
    parser.add_argument("--readme", type=pathlib.Path, default=ROOT / "README.md")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Exit 0 after reporting whether README would change",
    )
    args = parser.parse_args(argv)

    items = json.loads(args.inventory.read_text(encoding="utf-8"))
    if not isinstance(items, list):
        raise TypeError("inventory.json must be a JSON array")
    if args.check:
        content = args.readme.read_text(encoding="utf-8")
        start = content.find(START_MARKER)
        end = content.find(END_MARKER)
        if start == -1 or end == -1 or end < start:
            raise ValueError(f"README must contain {START_MARKER} before {END_MARKER}")
        expected = f"{START_MARKER}\n{render_table(items)}\n{END_MARKER}"
        changed = content[start : end + len(END_MARKER)] != expected
        print(f"readme: {'outdated' if changed else 'current'}")
        return 0

    changed = update_readme(args.readme, items)
    print(f"readme: {'updated' if changed else 'unchanged'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
