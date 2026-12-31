#!/usr/bin/env python3
#
# tools/build_site.py
# Copyright (C) 2026 Gill-Bates http://github.com/Gill-Bates
#

"""Render the complete GitHub Pages directory from inventory.json."""

from __future__ import annotations

import json
import pathlib
import shutil
import sys

from tools import generate_index, retention

ROOT = pathlib.Path(__file__).resolve().parent.parent


def build_site(
    root: pathlib.Path = ROOT, out: pathlib.Path | None = None
) -> dict[str, str]:
    target_dir = out if out is not None else root / "_site"
    items = json.loads((root / "inventory.json").read_text(encoding="utf-8"))
    if not isinstance(items, list):
        raise TypeError("inventory.json must be a JSON array")
    kept, _ = retention.partition_inventory(items)
    if not kept:
        pages = {
            "simple/index.html": (
                "<!DOCTYPE html>\n<html><head><title>Simple index</title></head><body>\n</body></html>\n"
            )
        }
    else:
        pages = generate_index.render(kept)
    if target_dir.exists():
        shutil.rmtree(target_dir)
    target_dir.mkdir(parents=True)
    shutil.copyfile(root / ".nojekyll", target_dir / ".nojekyll")
    for rel, content in pages.items():
        path = target_dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return pages


def main() -> int:
    build_site()
    return 0


if __name__ == "__main__":
    sys.exit(main())
