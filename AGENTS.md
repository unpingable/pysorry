# AGENTS.md — Working in this repo

This file is a **travel guide**, not a law.
If anything here conflicts with the user's explicit instructions, the user wins.

> Instruction files shape behavior; the user determines direction.

---

## Quick start

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/pytest
```

## Tests

```bash
.venv/bin/pytest
```

Always run tests before proposing commits. Never claim tests pass without running them.

---

## Safety and irreversibility

### Do not do these without explicit user confirmation
- Push to remote, create or close PRs and issues.
- Delete or rewrite git history.
- Publish to PyPI, run `twine upload`, or build release artifacts for distribution.
- Bump the version in `pyproject.toml` and tag a release.

### Preferred workflow
- Make changes in small, reviewable steps.
- Run tests locally before proposing commits.
- For any operation that affects external state (PyPI, GitHub remote), require explicit user confirmation.

---

## Repository layout

```
src/sorry/
  __init__.py    re-exports the public API
  _core.py       runtime sorry() and unfinished() decorator
  _scanner.py    import-aware AST visitor
  _cli.py        `sorry list` / `sorry check`
tests/
  test_core.py
  test_scanner.py
  test_cli.py
pyproject.toml   hatchling, py>=3.11, console_script `sorry`
```

---

## Coding conventions

- Python >= 3.11. PEP 604 union types. Type hints throughout.
- pytest for tests. No fixtures beyond `tmp_path` and `capsys`.
- `src/` layout. Public API lives in `sorry/__init__.py`; underscore-prefixed modules are internal.

---

## Invariants

1. `sorry(...)` always raises `UnprovenObligation`. The `NoReturn` annotation is load-bearing for type checkers.
2. The scanner is import-aware: only `from sorry import …` and `import sorry [as …]` resolve to obligations. No bare-name fallback.
3. All metadata to `sorry(...)` / `unfinished(...)` must be string literals at scan time. Non-literal metadata is INVALID.
4. `expires` is ISO `YYYY-MM-DD`. `today > expires` → EXPIRED. No grace period, no `never` sentinel.
5. `sorry check` exits 1 if any obligation exists. There is no `--warn-only`.

---

## What this is not

- Not a proof assistant. The Lean reference is aesthetic.
- Not a governance system. It marks holes at the source; it does not classify, route, or grade them.
- Not configurable via `pyproject.toml` or any rc file. The tool is hostile by design.
- Not a Jira replacement. Discharge is deleting the call.

---

## When you're unsure

Ask for clarification rather than guessing, especially around:
- Adding any softening flag (`--warn-only`, `--allow-expired`, `--ignore`, `--exclude`).
- Adding any persistence (config files, sqlite, JSON state).
- Loosening the literal-metadata constraint.
- Anything that changes `sorry check`'s binary exit semantics.

---

## Agent-specific instruction files

| Agent | File | Role |
|-------|------|------|
| Claude Code | `CLAUDE.md` | Full operational context, build details, conventions |
| Codex | `AGENTS.md` (this file) | Operating context + defaults |
| Any future agent | `AGENTS.md` (this file) | Start here |
