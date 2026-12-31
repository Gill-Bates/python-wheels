#!/usr/bin/env python3
#
# tools/retention.py
# Copyright (C) 2026 Gill-Bates http://github.com/Gill-Bates
#

"""Enforce automatic FIFO retention for the wheel inventory and GitHub Release assets.

Policy: keep the newest KEEP_VERSIONS (5 = latest + 4 previous) semantic versions per
normalized package name. When a 6th version is published, the oldest is pruned from
inventory.json and its GitHub Release asset (and the release/tag itself when empty and
unreferenced by any kept wheel) is deleted.
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import subprocess
import sys
from collections.abc import Callable
from urllib.parse import unquote, urlsplit

from tools import generate_index

ROOT = pathlib.Path(__file__).resolve().parent.parent
KEEP_VERSIONS = 5


def version_key(version: str) -> tuple[int, int, int]:
    """Return the numeric (major, minor, patch) key for a release version."""
    parts = version.split(".")
    if len(parts) != 3 or not all(part.isdigit() for part in parts):
        raise ValueError(f"invalid semantic version: {version!r}")
    return int(parts[0]), int(parts[1]), int(parts[2])


def release_target(url: str) -> tuple[str, str, str]:
    """Extract (owner/repo, tag, filename) from a GitHub Release download URL."""
    parsed = urlsplit(url)
    parts = parsed.path.split("/")
    if (
        parsed.scheme != "https"
        or parsed.netloc != "github.com"
        or len(parts) != 7
        or parts[3:5] != ["releases", "download"]
    ):
        raise ValueError(f"not a GitHub Release download URL: {url!r}")
    return f"{parts[1]}/{parts[2]}", unquote(parts[5]), unquote(parts[6])


def partition_inventory(
    inventory: list[dict[str, object]],
    keep: int = KEEP_VERSIONS,
) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    """Split inventory items into (kept, pruned), keeping the newest `keep` versions per package."""
    if keep < 1:
        raise ValueError("keep must be at least 1")
    versions_by_stream: dict[tuple[str, str], set[tuple[int, int, int]]] = {}
    parsed_items: list[
        tuple[dict[str, object], tuple[str, str], tuple[int, int, int]]
    ] = []
    for item in inventory:
        name = generate_index.normalize(item.get("name"))
        filename = item.get("filename")
        if not isinstance(filename, str):
            raise TypeError("invalid wheel filename")
        match = generate_index.RELEASE_WHEEL.fullmatch(filename)
        if match is None:
            raise ValueError(f"unsupported wheel filename: {filename!r}")
        stream = (name, match["abi"])
        key = version_key(match["version"])
        versions_by_stream.setdefault(stream, set()).add(key)
        parsed_items.append((item, stream, key))

    kept_versions = {
        stream: set(sorted(keys, reverse=True)[:keep])
        for stream, keys in versions_by_stream.items()
    }
    kept, pruned = [], []
    for item, stream, key in parsed_items:
        (kept if key in kept_versions[stream] else pruned).append(item)
    return kept, pruned


def _default_run_gh(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["gh", *args], capture_output=True, text=True, check=False)


def _is_not_found(result: subprocess.CompletedProcess[str]) -> bool:
    output = f"{result.stdout}\n{result.stderr}".lower()
    return "404" in output or "not found" in output or "asset not found" in output


def prune_github_releases(
    pruned: list[dict[str, object]],
    kept: list[dict[str, object]],
    *,
    repository: str,
    run_gh: Callable[[list[str]], subprocess.CompletedProcess[str]] = _default_run_gh,
) -> list[str]:
    """Delete pruned wheel assets and any unreferenced empty releases in `repository`."""
    kept_tags = set()
    for item in kept:
        repo, tag, _ = release_target(str(item["url"]))
        if repo == repository:
            kept_tags.add(tag)

    deleted_assets: list[str] = []
    candidate_tags: set[str] = set()
    for item in pruned:
        repo, tag, filename = release_target(str(item["url"]))
        if repo != repository:
            continue
        candidate_tags.add(tag)
        result = run_gh(
            ["release", "delete-asset", tag, filename, "--repo", repository, "--yes"]
        )
        if result.returncode == 0 or _is_not_found(result):
            deleted_assets.append(f"{tag}/{filename}")
        else:
            raise RuntimeError(
                f"failed to delete asset {tag}/{filename}: {result.stderr.strip()}"
            )

    for tag in sorted(candidate_tags - kept_tags):
        view = run_gh(
            [
                "release",
                "view",
                tag,
                "--repo",
                repository,
                "--json",
                "assets",
                "--jq",
                ".assets | length",
            ]
        )
        if view.returncode != 0:
            if _is_not_found(view):
                continue
            raise RuntimeError(
                f"failed to inspect release {tag}: {view.stderr.strip()}"
            )
        if view.stdout.strip() == "0":
            delete = run_gh(
                [
                    "release",
                    "delete",
                    tag,
                    "--repo",
                    repository,
                    "--cleanup-tag",
                    "--yes",
                ]
            )
            if delete.returncode != 0 and not _is_not_found(delete):
                raise RuntimeError(
                    f"failed to delete empty release {tag}: {delete.stderr.strip()}"
                )
    return deleted_assets


def _write_inventory(path: pathlib.Path, items: list[dict[str, object]]) -> None:
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(items, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--inventory", type=pathlib.Path, default=ROOT / "inventory.json"
    )
    parser.add_argument("--keep", type=int, default=KEEP_VERSIONS)
    parser.add_argument("--repository", default=os.environ.get("GITHUB_REPOSITORY", ""))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--check",
        action="store_true",
        help="Report whether pruning is needed without modifying state",
    )
    mode.add_argument(
        "--apply",
        action="store_true",
        help="Delete pruned release assets and rewrite inventory.json",
    )
    args = parser.parse_args(argv)

    items = json.loads(args.inventory.read_text(encoding="utf-8"))
    if not isinstance(items, list):
        raise TypeError("inventory.json must be a JSON array")
    kept, pruned = partition_inventory(items, keep=args.keep)
    has_pruned = bool(pruned)

    if args.check:
        output_file = os.environ.get("GITHUB_OUTPUT")
        if output_file:
            with pathlib.Path(output_file).open("a", encoding="utf-8") as handle:
                handle.write(f"has_pruned={'true' if has_pruned else 'false'}\n")
        print(f"retention: keep={len(kept)} prune={len(pruned)}")
        return 0

    if not args.apply or not has_pruned:
        print(f"retention: keep={len(kept)} prune={len(pruned)} (no changes)")
        return 0

    if not args.repository:
        raise ValueError("--repository or GITHUB_REPOSITORY is required with --apply")
    deleted = prune_github_releases(pruned, kept, repository=args.repository)
    _write_inventory(args.inventory, kept)
    print(
        f"retention: pruned {len(pruned)} inventory entries, deleted {len(deleted)} assets"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
