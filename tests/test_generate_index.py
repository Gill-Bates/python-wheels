#!/usr/bin/env python3
#
# tests/test_generate_index.py
# Copyright (C) 2026 Gill-Bates http://github.com/Gill-Bates
#

"""Tests for the offline simple-index renderer."""

import copy
from html.parser import HTMLParser

import pytest
import tools.generate_index as index


def item():
    filename = "gillbates_demo-1.0.0-cp314-cp314-manylinux_2_28_x86_64.whl"
    return {
        "name": "Gillbates_Demo",
        "filename": filename,
        "url": f"https://github.com/owner/repo/releases/download/v1/{filename}",
        "sha256": "a" * 64,
        "requires_python": ">=3.14,<3.15",
    }


def test_deterministic_pages_and_escaping():
    first = item()
    first["yanked"] = 'bad "build" & <test>'
    second = copy.copy(first)
    second["filename"] = second["filename"].replace("x86_64", "aarch64")
    second["url"] = second["url"].replace("x86_64", "aarch64")
    pages = index.render([first, second])
    assert pages == index.render([second, first])
    parser = HTMLParser()
    parser.feed(pages["simple/gillbates-demo/index.html"])
    assert (
        'data-yanked="bad &quot;build&quot; &amp; &lt;test&gt;"'
        in pages["simple/gillbates-demo/index.html"]
    )
    assert "#sha256=" + "a" * 64 in pages["simple/gillbates-demo/index.html"]
    assert 'href="gillbates-demo/"' in pages["simple/index.html"]


@pytest.mark.parametrize(
    "field,value",
    [
        ("name", "../demo"),
        ("sha256", "a" * 63),
        ("url", "https://evil.test/repo/a.whl"),
        ("url", "https://github.com/owner/repo/releases/download/v1/other.whl"),
        ("requires_python", None),
        ("yanked", False),
    ],
)
def test_invalid_inventory_rejected(field, value):
    entry = item()
    entry[field] = value
    with pytest.raises(ValueError):
        index.render([entry])


def test_duplicate_wheel_rejected():
    with pytest.raises(ValueError):
        index.render([item(), item()])


def test_incomplete_or_unsupported_release_rejected():
    first = item()
    with pytest.raises(ValueError, match="both release architectures"):
        index.render([first])
    second = copy.copy(first)
    second["filename"] = (
        second["filename"].replace("x86_64", "aarch64").replace("1.0.0", "1.0.1")
    )
    second["url"] = second["url"].replace("x86_64", "aarch64").replace("1.0.0", "1.0.1")
    with pytest.raises(ValueError, match="both release architectures"):
        index.render([first, second])
    second["filename"] = second["filename"].replace("manylinux_2_28", "linux")
    second["url"] = second["url"].replace("manylinux_2_28", "linux")
    with pytest.raises(ValueError, match="supported cp314"):
        index.render([first, second])


def test_normalization_and_url_controls():
    assert index.normalize("Foo__Bar..Baz") == "foo-bar-baz"
    for control in ("\n", "\r", "\t", "\0", " "):
        entry = item()
        entry["url"] = control + entry["url"]
        with pytest.raises(ValueError):
            index.render([entry])


def test_duplicate_json_fields_rejected():
    with pytest.raises(ValueError):
        index.unique_object([("url", "first"), ("url", "second")])
