# Contributing to `design-os-voice-ux`

Thank you for contributing to **DESIGN:OS Voice UX** (`DESIGN:OS`).

## Verification Gate Before Submitting a PR

Every pull request must pass both commands before merge. They need Python 3.9 or later and nothing else.

```bash
python3 scripts/self_check.py
```

```bash
python3 -m unittest discover -s tests
```

A new chapter also needs a line in `skills/design-os-voice-ux/SKILL.md`, or no agent will open it. The self-check fails without it.

## Guidelines

1. **Zero Telemetry**: Never introduce external network calls, analytics, or unpinned runtime dependencies.
2. **Progressive Context Disclosure**: Keep `skills/design-os-voice-ux/SKILL.md` concise (~150 lines) and place detailed recipes in `docs/cookbook.md`.
3. **Conventional Commits**: Use `feat:`, `fix:`, `docs:`, or `chore:` commit prefixes.
