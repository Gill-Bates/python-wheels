#!/usr/bin/env python3
#
# tests/test_update_readme.py
# Copyright (C) 2026 Gill-Bates http://github.com/Gill-Bates
#

"""Tests for automatic README package table generation."""

import pytest

from tests.test_retention import make_release
from tools import generate_index, update_readme


def test_empty_inventory_renders_placeholder():
    assert update_readme.render_table([]) == "_No packages published yet._"


def test_table_renders_three_columns_with_latest_badge_and_purpose():
    inventory = []
    for version in ("0.1.0", "0.2.0", "0.9.0", "0.10.0", "0.10.1", "0.10.2"):
        items = make_release("gillbates-alpha", version)
        for entry in items:
            entry["summary"] = f"Alpha helper {version}"
        inventory += items
    inventory += make_release("gillbates-beta", "1.0.0")

    table = update_readme.render_table(inventory)
    assert "| Name | Version | Purpose |" in table
    assert (
        "| [`gillbates-alpha`](https://gill-bates.github.io/python-wheels/simple/gillbates-alpha/) "
        "| ![v0.10.2](https://img.shields.io/badge/v0.10.2-168B75?style=flat-square) "
        "| Alpha helper 0.10.2 |"
    ) in table
    assert (
        "| [`gillbates-beta`](https://gill-bates.github.io/python-wheels/simple/gillbates-beta/) "
        "| ![v1.0.0](https://img.shields.io/badge/v1.0.0-168B75?style=flat-square) "
        "| — |"
    ) in table
    assert "0.1.0" not in table
    assert generate_index.render(inventory[:2])


def test_update_readme_is_idempotent_and_requires_markers(tmp_path):
    readme = tmp_path / "README.md"
    readme.write_text(
        "# Title\n\n<!-- PACKAGES:START -->\nold\n<!-- PACKAGES:END -->\n\nFooter\n",
        encoding="utf-8",
    )
    inv = make_release("gillbates-demo", "1.2.3")
    assert update_readme.update_readme(readme, inv) is True
    first = readme.read_text(encoding="utf-8")
    assert "v1.2.3" in first and "Footer" in first and "old" not in first
    assert update_readme.update_readme(readme, inv) is False

    readme.write_text("# No markers\n", encoding="utf-8")
    with pytest.raises(ValueError, match="PACKAGES:START"):
        update_readme.update_readme(readme, inv)
