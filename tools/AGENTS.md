<!-- Parent: ../AGENTS.md -->
<!-- Generated: 2026-12-31 | Updated: 2026-12-31 -->
# tools

## Purpose
Standard-library-only Python tools powering the PEP 503 simple index, GitHub Pages output, per-ABI FIFO release retention and the generated `README.md` package table.

## Key Files
| File | Description |
|------|-------------|
| `generate_index.py` | Strict PEP 503 HTML generator; validates names, multi-ABI `cp3*` filenames, paired `x86_64`/`aarch64` releases, GitHub Release URLs, SHA-256 digests and optional `summary` |
| `build_site.py` | Renders `_site/simple/` from `inventory.json` after applying `retention.partition_inventory()` |
| `retention.py` | Keeps newest `KEEP_VERSIONS = 5` semantic versions per `(normalized_name, abi)` and deletes pruned assets plus unreferenced empty releases in the owning repository |
| `update_readme.py` | Replaces only `<!-- PACKAGES:START -->`..`<!-- PACKAGES:END -->` in `README.md` with the 3-column `Name | Version | Purpose` table |

## For AI Agents

### Working In This Directory
- Keep all modules dependency-free (Python 3.14 standard library only).
- `retention.py` must group by `(name, abi)` so a Python minor upgrade never evicts the previous ABI's retained builds.
- `prune_github_releases()` must only modify releases belonging to `repository` and treat HTTP 404 deletes as idempotent.

### Testing Requirements
- Run `PYTHONPATH=. pytest -q -p no:cacheprovider tests/` and `ruff check tools/ tests/`.
