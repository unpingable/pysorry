# CLAUDE.md — Instructions for Claude Code

## What This Is

pysorry: mark unfinished Python code as structured debt that CI can find and refuse to ship.

## What This Is Not

- Not a proof assistant. The Lean reference is aesthetic; this is a TODO with calendar teeth.
- Not a governance system. It marks holes at the source; it does not classify, route, or grade them.
- Not configurable. No `--warn-only`, no per-path policy, no `pyproject` policy section.

## Invariants

1. `sorry(...)` always raises `UnprovenObligation`. The `NoReturn` annotation is load-bearing for type checkers.
2. The scanner is import-aware: only `from sorry import …` and `import sorry [as …]` resolve to obligations. No bare-name fallback.
3. All `sorry(...)` / `unfinished(...)` metadata must be string literals at scan time. Non-literal metadata is INVALID by construction.
4. `expires` is ISO `YYYY-MM-DD` and means "valid through that date." `today > expires` → EXPIRED. No grace period, no `never` sentinel.
5. `sorry check` exits 1 if any obligation exists (open, expired, or invalid). No softening flags.

## Quick Start

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/pytest
.venv/bin/sorry list src tests
.venv/bin/sorry check src
```

## Project Structure

- `src/sorry/_core.py` — runtime `sorry()` and `unfinished()` decorator.
- `src/sorry/_scanner.py` — import-aware AST visitor.
- `src/sorry/_cli.py` — `sorry list` and `sorry check` subcommands.
- `tests/` — pytest. ~30 cases across core, scanner, CLI.

## Conventions

- License: Apache-2.0
- Python >= 3.11. PEP 604 unions (`str | None`). Type hints throughout.
- pytest. No fixtures beyond `tmp_path` and `capsys`.
- Distribution name `pysorry`, import name `sorry` — they differ on purpose; do not collapse them.

## Don't

- Do not add a config file (`pyproject` policy section, `.sorryrc`, or otherwise). The tool's hostility is a feature.
- Do not add `--warn-only`, `--allow-expired`, or any other softening flag to `check`.
- Do not add a "discharge" subcommand. Discharge is `git rm` of the call site.
- Do not extend the scanner to follow re-exports or relative imports. Import-aware, not clairvoyant.
- Do not make `@sorry(...)` work as a decorator. Use `@unfinished(...)`. They are separate by design — decorators run at import time and `sorry(...)` raises immediately.
- Do not publish to PyPI. The token at `~/git/claude/pypi` is not authorization.
