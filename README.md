# Gill-Bates Python Wheels

Public PEP 503 package index hosting compiled, stripped Linux `cp314` `manylinux_2_28` (`x86_64` and `aarch64`) wheels.
Wheels are stored as immutable GitHub Release assets; Git history holds only the approved `inventory.json` and the index generator.

## Index URL

```text
https://gill-bates.github.io/python-wheels/simple/
```

## Usage with `uv`

Bind every direct and transitive `gillbates-*` package explicitly to this index:

```toml
[[tool.uv.index]]
name = "gillbates"
url = "https://gill-bates.github.io/python-wheels/simple/"
explicit = true

[tool.uv.sources]
gillbates-<name> = { index = "gillbates" }
```

## Usage with `pip`

Use hash-pinned requirements (`--require-hashes`) with the index URL to prevent dependency confusion.

## License

Each wheel carries its own license metadata and license file. Proprietary distributions are subject to the terms bundled inside the wheel.
