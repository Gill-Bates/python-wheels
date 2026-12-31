<!-- Parent: ../AGENTS.md -->
<!-- Generated: 2026-12-31 | Updated: 2026-12-31 -->
# .github

## Purpose
GitHub Actions automation for deploying the PEP 503 wheel index to GitHub Pages and automatically pruning old releases / syncing `README.md`.

## Subdirectories
| Directory | Purpose |
|-----------|---------|
| `workflows/` | `wheels.yml` (build → deploy → prune & README sync); see `workflows/AGENTS.md` |

## For AI Agents

### Working In This Directory
- Keep write permissions isolated to the job that needs them (`pages: write` on `deploy`, `contents: write` on `prune`).
- Maintain `[skip ci]` on automated bot commits so `wheels.yml` cannot loop.
