#!/usr/bin/env python3
#
# tests/test_retention.py
# Copyright (C) 2026 Gill-Bates http://github.com/Gill-Bates
#

"""Tests for automatic FIFO retention (latest 5 versions per package)."""

import json
import subprocess

import pytest

import tools.build_site as site
from tools import retention


def make_release(
    name: str,
    version: str,
    *,
    tag: str | None = None,
    repo: str = "Gill-Bates/python-wheels",
) -> list[dict[str, object]]:
    dist = name.replace("-", "_").lower()
    release_tag = tag or f"{name}-v{version}"
    items = []
    for arch in ("x86_64", "aarch64"):
        filename = f"{dist}-{version}-cp314-cp314-manylinux_2_28_{arch}.whl"
        items.append(
            {
                "name": name,
                "filename": filename,
                "url": f"https://github.com/{repo}/releases/download/{release_tag}/{filename}",
                "sha256": "a" * 64,
                "requires_python": ">=3.14,<3.15",
            }
        )
    return items


def test_five_versions_are_kept_and_sixth_prunes_oldest():
    versions = ["0.1.0", "0.2.0", "0.9.0", "0.10.0", "0.10.1"]
    inventory = [
        item for version in versions for item in make_release("gillbates-demo", version)
    ]
    kept, pruned = retention.partition_inventory(inventory)
    assert len(kept) == 10
    assert pruned == []

    inventory += make_release("gillbates-demo", "0.10.2")
    kept, pruned = retention.partition_inventory(inventory)
    assert len(kept) == 10
    assert len(pruned) == 2
    assert {item["filename"] for item in pruned} == {
        item["filename"] for item in make_release("gillbates-demo", "0.1.0")
    }


def test_semantic_version_ordering_and_per_package_isolation():
    inventory = []
    for version in ("0.1.9", "0.1.10", "0.2.0", "0.9.0", "0.10.0", "1.0.0"):
        inventory += make_release("gillbates-alpha", version)
    for version in ("0.1.0", "0.1.1"):
        inventory += make_release("gillbates-beta", version)
    kept, pruned = retention.partition_inventory(inventory)
    assert {item["filename"] for item in pruned} == {
        item["filename"] for item in make_release("gillbates-alpha", "0.1.9")
    }
    assert len(kept) == 14


def test_keep_must_be_positive():
    with pytest.raises(ValueError, match="at least 1"):
        retention.partition_inventory([], keep=0)


def test_prune_github_releases_handles_shared_empty_and_foreign_releases():
    kept = make_release("gillbates-shared", "1.0.0", tag="shared-bundle")
    pruned = (
        make_release("gillbates-old", "0.1.0", tag="old-only")
        + make_release("gillbates-old", "0.2.0", tag="shared-bundle")
        + make_release(
            "gillbates-foreign", "0.1.0", tag="foreign-tag", repo="other/repo"
        )
    )
    calls: list[list[str]] = []

    def fake_gh(args: list[str]) -> subprocess.CompletedProcess[str]:
        calls.append(args)
        if args[:2] == ["release", "view"]:
            return subprocess.CompletedProcess(args, 0, stdout="0\n", stderr="")
        if args[:3] == ["release", "delete-asset", "old-only"] and "aarch64" in args[3]:
            return subprocess.CompletedProcess(
                args, 1, stdout="", stderr="HTTP 404: asset not found"
            )
        return subprocess.CompletedProcess(args, 0, stdout="", stderr="")

    deleted = retention.prune_github_releases(
        pruned, kept, repository="Gill-Bates/python-wheels", run_gh=fake_gh
    )
    assert len(deleted) == 4
    assert not any("foreign-tag" in call for call in calls)
    assert [
        "release",
        "view",
        "old-only",
        "--repo",
        "Gill-Bates/python-wheels",
        "--json",
        "assets",
        "--jq",
        ".assets | length",
    ] in calls
    assert [
        "release",
        "delete",
        "old-only",
        "--repo",
        "Gill-Bates/python-wheels",
        "--cleanup-tag",
        "--yes",
    ] in calls
    assert not any(call[:3] == ["release", "delete", "shared-bundle"] for call in calls)


def test_build_site_renders_only_retained_versions(tmp_path):
    inventory = [
        item
        for version in ("1.0.0", "1.0.1", "1.0.2", "1.0.3", "1.0.4", "1.0.5")
        for item in make_release("gillbates-demo", version)
    ]
    (tmp_path / "inventory.json").write_text(json.dumps(inventory), encoding="utf-8")
    (tmp_path / ".nojekyll").write_text("", encoding="utf-8")
    pages = site.build_site(root=tmp_path, out=tmp_path / "_site")
    html = pages["simple/gillbates-demo/index.html"]
    assert "1.0.0" not in html
    for version in ("1.0.1", "1.0.2", "1.0.3", "1.0.4", "1.0.5"):
        assert version in html


def test_retention_keeps_previous_python_abi_builds_separately():
    inventory = []
    for version in ("0.1.0", "0.2.0"):
        inventory += make_release("gillbates-demo", version)
    for version in ("1.0.0", "1.0.1", "1.0.2", "1.0.3", "1.0.4", "1.0.5"):
        for item in make_release("gillbates-demo", version):
            item["filename"] = item["filename"].replace("cp314-cp314", "cp315-cp315")
            item["url"] = item["url"].replace("cp314-cp314", "cp315-cp315")
            inventory.append(item)
    kept, pruned = retention.partition_inventory(inventory)
    assert len(pruned) == 2
    assert all(
        "cp315-cp315" in str(item["filename"]) and "1.0.0" in str(item["filename"])
        for item in pruned
    )
    assert sum("cp314-cp314" in str(item["filename"]) for item in kept) == 4
    assert sum("cp315-cp315" in str(item["filename"]) for item in kept) == 10
