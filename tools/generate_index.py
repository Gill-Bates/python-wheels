#!/usr/bin/env python3
#
# tools/generate_index.py
# Copyright (C) 2026 Gill-Bates http://github.com/Gill-Bates
#

"""Render a PEP 503 index from a complete, approved inventory read from standard input.

Each JSON array item has name, filename, url, sha256, requires_python, and optional
yanked (a string, including an empty string, or null). Output is a JSON object mapping
relative index paths to HTML. Approval, completeness and asset availability belong to
the caller and are not established by this renderer.
"""

import html
import json
import re
import sys
from urllib.parse import unquote, urlsplit

NAME = re.compile(r"[A-Za-z0-9]+(?:[-_.]+[A-Za-z0-9]+)*\Z")
FILENAME = re.compile(
    r"[A-Za-z0-9_]+-[A-Za-z0-9_.!]+(?:-[A-Za-z0-9_]+)?-[A-Za-z0-9_.]+-[A-Za-z0-9_.]+-[A-Za-z0-9_.]+\.whl\Z"
)
DIGEST = re.compile(r"[0-9a-f]{64}\Z")
RELEASE_WHEEL = re.compile(
    r"(?P<name>[A-Za-z0-9_]+)-(?P<version>[0-9]+\.[0-9]+\.[0-9]+)-"
    r"(?P<abi>cp3[0-9]+)-(?P=abi)-manylinux_2_28_(?P<arch>x86_64|aarch64)\.whl\Z"
)
ARCHITECTURES = frozenset({"x86_64", "aarch64"})


def normalize(name: str) -> str:
    """Normalize a distribution name according to PEP 503."""
    if not isinstance(name, str) or not NAME.fullmatch(name):
        raise ValueError("invalid project name")
    return re.sub(r"[-_.]+", "-", name).lower()


def render(inventory: object) -> dict[str, str]:
    """Render project and root pages from an approved complete inventory.

    Raises:
        ValueError: An item is malformed or has a conflicting filename.
    """
    if not isinstance(inventory, list) or not inventory:
        raise ValueError("inventory must be a nonempty array")
    projects: dict[str, dict[str, str]] = {}
    filenames: set[str] = set()
    releases: dict[tuple[str, str], set[str]] = {}
    for item in inventory:
        if not isinstance(item, dict) or set(item) - {
            "name",
            "filename",
            "url",
            "sha256",
            "requires_python",
            "yanked",
            "summary",
        }:
            raise ValueError("invalid inventory item")
        summary = item.get("summary")
        if summary is not None and (
            not isinstance(summary, str)
            or any(ord(char) < 32 or ord(char) == 127 for char in summary)
        ):
            raise ValueError("invalid summary metadata")
        name = normalize(item.get("name"))
        filename, url, digest, python = (
            item.get(k) for k in ("filename", "url", "sha256", "requires_python")
        )
        yanked = item.get("yanked")
        if not isinstance(filename, str) or not FILENAME.fullmatch(filename):
            raise ValueError("invalid wheel filename")
        if normalize(filename.split("-", 1)[0]) != name or filename in filenames:
            raise ValueError("wheel name mismatch or duplicate filename")
        filenames.add(filename)
        wheel = RELEASE_WHEEL.fullmatch(filename)
        if wheel is None:
            raise ValueError("wheel is not a supported cp314 manylinux_2_28 release")
        release = releases.setdefault((name, wheel["abi"], wheel["version"]), set())
        if wheel["arch"] in release:
            raise ValueError("duplicate architecture for package version")
        release.add(wheel["arch"])
        if not isinstance(url, str) or any(
            ord(char) < 33 or ord(char) == 127 for char in url
        ):
            raise ValueError("invalid asset URL")
        parsed = urlsplit(url)
        parts = parsed.path.split("/")
        if (
            parsed.scheme != "https"
            or parsed.netloc != "github.com"
            or parsed.query
            or parsed.fragment
            or len(parts) != 7
            or parts[3:5] != ["releases", "download"]
            or not all(
                re.fullmatch(r"[A-Za-z0-9_.-]+", parts[i])
                and parts[i] not in {".", ".."}
                for i in (1, 2, 5)
            )
            or unquote(parts[-1]) != filename
        ):
            raise ValueError("asset URL must name a GitHub release wheel")
        if not isinstance(digest, str) or not DIGEST.fullmatch(digest):
            raise ValueError("invalid SHA256 digest")
        if (
            not isinstance(python, str)
            or not python
            or (yanked is not None and not isinstance(yanked, str))
            or any(
                ord(char) < 32 or ord(char) == 127 for char in python + (yanked or "")
            )
        ):
            raise ValueError("invalid metadata")
        attrs = f' href="{html.escape(url + "#sha256=" + digest, quote=True)}"'
        attrs += f' data-requires-python="{html.escape(python, quote=True)}"'
        if yanked is not None:
            attrs += f' data-yanked="{html.escape(yanked, quote=True)}"'
        projects.setdefault(name, {})[filename] = (
            f"<a{attrs}>{html.escape(filename)}</a>"
        )
    if any(architectures != ARCHITECTURES for architectures in releases.values()):
        raise ValueError("each package version requires both release architectures")
    root = "\n".join(f'<a href="{name}/">{name}</a>' for name in sorted(projects))
    root_header = (
        "<!DOCTYPE html>\n<html><head><title>Simple index</title></head><body>\n"
    )
    pages = {"simple/index.html": f"{root_header}{root}\n</body></html>\n"}
    for name, wheels in sorted(projects.items()):
        links = "\n".join(wheels[key] for key in sorted(wheels))
        pages[f"simple/{name}/index.html"] = (
            f"<!DOCTYPE html>\n<html><head><title>{name}</title></head><body>\n{links}\n</body></html>\n"
        )
    return pages


def unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    """Reject duplicate fields in an inventory object."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate inventory field")
        result[key] = value
    return result


def main() -> int:
    """Write generated pages as a JSON object to standard output."""
    try:
        pages = render(json.load(sys.stdin, object_pairs_hook=unique_object))
    except (ValueError, TypeError) as error:
        print(f"Invalid inventory: {error}", file=sys.stderr)
        return 1
    json.dump(pages, sys.stdout, sort_keys=True, ensure_ascii=True)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
