<h1 align="center">Gill-Bates Python Wheels</h1>

<h3 align="center">Public PEP 503 index for compiled Linux cp314 manylinux_2_28 wheels.</h3>

<p align="center">
  <img src="https://img.shields.io/badge/Python-cp314-3776AB?logo=python&logoColor=white" alt="Python cp314">
  <img src="https://img.shields.io/badge/Platform-linux%2Famd64%20%7C%20linux%2Farm64-lightgrey?logo=linux&logoColor=white" alt="Supported Platforms">
</p>
<p align="center">
  <a href="https://gill-bates.github.io/python-wheels/simple/"><img src="https://img.shields.io/badge/PEP%20503%20Index-168B75?style=for-the-badge&logo=pypi&logoColor=white" alt="PEP 503 Index"></a>
  <a href="https://github.com/Gill-Bates/python-wheels/releases"><img src="https://img.shields.io/badge/Releases-34495E?style=for-the-badge&logo=github&logoColor=white" alt="Releases"></a>
</p>

Consume-only wheel store populated automatically by the private release pipeline (`ci-<run_id>` GitHub Release assets). Git history holds only `inventory.json`, the index generator and the retention workflow.

- **Index URL:** `https://gill-bates.github.io/python-wheels/simple/`
- **Retention:** Automatic — latest **5 versions** per package and Python ABI (newest + 4 previous); publishing a 6th prunes the oldest of that ABI, leaving older ABIs untouched.

## Packages

<!-- PACKAGES:START -->
_No packages published yet._
<!-- PACKAGES:END -->

## Usage

### `uv`

Bind every direct and transitive `gillbates-*` package explicitly to this index:

```toml
[[tool.uv.index]]
name = "gillbates"
url = "https://gill-bates.github.io/python-wheels/simple/"
explicit = true

[tool.uv.sources]
gillbates-<name> = { index = "gillbates" }
```

### `pip`

Use `--require-hashes` with the index URL to prevent dependency confusion.

## License

Each wheel carries its own license metadata and file. Proprietary distributions follow the terms bundled inside the wheel.

<p align="center">
  <a href="https://www.buymeacoffee.com/tnsteinerx">
    <img src="https://img.buymeacoffee.com/button-api/?text=Buy%20me%20a%20beer&emoji=%F0%9F%8D%BA&slug=tnsteinerx&button_colour=FFDD00&font_colour=000000&font_family=Cookie&outline_colour=000000&coffee_colour=ffffff" alt="Buy Me A Coffee">
  </a>
</p>
