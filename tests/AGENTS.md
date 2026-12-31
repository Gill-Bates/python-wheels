<!-- Parent: ../AGENTS.md -->
<!-- Generated: 2026-12-31 | Updated: 2026-12-31 -->
# tests

## Purpose
Unit tests for the offline PEP 503 renderer, per-ABI FIFO retention and automated `README.md` package table updates.

## Key Files
| File | Description |
|------|-------------|
| `test_generate_index.py` | Deterministic rendering, escaping, invalid inventory rejection, architecture pairing and duplicate-field checks |
| `test_retention.py` | 5→6 FIFO boundary, semantic version sorting, per-package and per-ABI (`cp314`/`cp315`) isolation, shared/empty/foreign release handling and `build_site` filtering |
| `test_update_readme.py` | Empty placeholder, 3-column table with badge and optional `summary`/fallback, idempotency and required markers |

## For AI Agents

### Working In This Directory
- Fake `gh` calls via the `run_gh` callable instead of hitting GitHub in unit tests.
- Run: `PYTHONPATH=. pytest -q -p no:cacheprovider tests/`
