<!-- Generated: 2026-12-31 | Updated: 2026-12-31 -->
# python-wheels

## Purpose
Public, consume-only PEP 503 wheel index hosting compiled, stripped Linux `manylinux_2_28` (`x86_64` and `aarch64`) wheels published from the private `Gill-Bates/python-libraries` repository. Wheels live as GitHub Release assets; Git holds only `inventory.json`, the index generator, retention/README automation, and tests.

## Subdirectories
| Directory | Purpose |
|-----------|---------|
| `tools/` | Index renderer, Pages site builder, per-ABI FIFO retention and README table generator; see `tools/AGENTS.md` |
| `tests/` | Unit tests for index generation, retention and README syncing; see `tests/AGENTS.md` |
| `.github/` | GitHub Pages deploy and automatic prune/sync workflow; see `.github/AGENTS.md` |

## Key Files
| File | Description |
|------|-------------|
| `inventory.json` | Approved wheel inventory (source of truth for Pages, retention and README) |
| `README.md` | Public entry page; the table between `<!-- PACKAGES:START -->` and `<!-- PACKAGES:END -->` is generated automatically |
| `.nojekyll` | Disables Jekyll on GitHub Pages so `simple/` serves raw HTML |

## For AI Agents

### Working In This Directory
- Never store source code, private repository URLs, tokens or wheel binaries in Git history.
- Keep retention strictly **per `(package, Python ABI)`**: newest 5 versions (`KEEP_VERSIONS = 5`) so switching Python minor versions preserves older ABI wheels.
- Keep README tables concise: 3 columns (`Name | Version | Purpose`).

### Testing Requirements
```bash
PYTHONPATH=. pytest -q -p no:cacheprovider tests/
ruff check tools/ tests/
ruff format --check tools/ tests/
```

## Dependencies

### Internal
- Populated one-way by `Gill-Bates/python-libraries` (`.github/workflows/publish-public-wheels.yml`).

### External
- GitHub Releases, GitHub Pages, `shields.io`, Python 3.14 standard library, `pytest` (dev).
