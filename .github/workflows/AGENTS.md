<!-- Parent: ../AGENTS.md -->
<!-- Generated: 2026-12-31 | Updated: 2026-12-31 -->
# workflows

## Purpose
GitHub Actions workflow (`wheels.yml`) that builds and deploys the PEP 503 simple index, then prunes superseded release assets and syncs `inventory.json` and `README.md`.

## Key Files
| File | Description |
|------|-------------|
| `wheels.yml` | Runs on `push` to `main` (`inventory.json`, `tools/**`, `.nojekyll`, `wheels.yml`) and `workflow_dispatch`. Job order: `build` (retention check, README check, `_site` build, upload Pages artifact) → `deploy` (GitHub Pages) → `prune` (only on `main` push when `has_pruned` or README outdated: deletes pruned assets/empty unreferenced releases, updates `README.md`, pushes `[skip ci]`). |

## For AI Agents

### Working In This Directory
- Define `PYTHON_VERSION: '3.14'` once at workflow-level `env:` and reference `${{ env.PYTHON_VERSION }}` in every `setup-python` step.
- Never delete old release assets before `deploy` succeeds (prevents 404s while the previous index is still live).
- Pin every third-party action to a full commit SHA with a version comment.

### Testing Requirements
- Validate with `actionlint` (when installed) and run the tests in `../../tests/`.
