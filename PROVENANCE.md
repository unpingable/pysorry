# Provenance

This project is human-directed and AI-assisted. Final design authority,
acceptance criteria, and editorial control rest with the human author.
AI contributions were material and are categorized below by function.

## Human authorship

The author defined the project direction, requirements, and design intent.
AI systems contributed proposals, drafts, implementation, and critique under
author supervision; they did not independently determine project goals or
deployment decisions. The author reviewed, revised, or rejected AI-generated
output throughout development.

## AI-assisted collaboration

### Architectural design and V0 scoping

Lead collaboration: ChatGPT (OpenAI). Shaped the V0 API surface, including
the separation between `sorry()` (runtime, `NoReturn`) and `unfinished(...)`
(decorator); the literal-only metadata constraint; the binary
`sorry list` / `sorry check` command split; the strict no-config,
no-warn-only, no-discharge-subcommand posture; and the choice of `pysorry`
distribution name with `sorry` import name.

### Design refinement and stress-testing

Lead collaboration: Gemini (Google). Pushed on the runtime-versus-scanner
expiration semantics — clarified that runtime expiration was theater because
`sorry()` always raises, locating the real teeth in the AST scanner's date
check. Also contributed the OPEN / EXPIRED / INVALID bucket framing.

### Adversarial validation

Lead collaboration: DeepSeek. Provided audience framing ("very useful, but
specifically for teams who have been hurt before") and surfaced tradeoffs
of strict-by-default behavior, including the `expires=null` / `never`
proposal that was ultimately rejected to prevent metadata laundering.

### Implementation, tests, and integration

Lead collaboration: Claude (Anthropic) via Claude Code. Heavy contributions
to source code (`_core.py`, `_scanner.py`, `_cli.py`), test suites, packaging
configuration, and integration of architectural decisions into working code.

## Provenance basis and limits

This document is a functional attribution record based on commit history,
co-author trailers (where present), project notes, and documented working
sessions. It is not a complete forensic account of all contributions.

Some AI contributions (especially design critique, rejected alternatives,
and footguns avoided) may not appear in repository artifacts or commit
metadata.

Model names/tools are recorded at the platform level (e.g., ChatGPT,
Claude Code); exact model versions may vary across sessions and are not
exhaustively reconstructed here.

## What this document does not claim

- No exact proportional attribution. Contributions are categorized by
  function, not quantified by token count or lines of code.
- Design and implementation were not cleanly sequential. Architecture
  informed code, code revealed design gaps, and the feedback loop was
  continuous.
- "Footguns avoided" and "ideas that didn't ship" are real contributions
  that leave no artifact. This document cannot fully account for them.

---

This document reflects the project state as of 2026-05-01 and may be revised.
