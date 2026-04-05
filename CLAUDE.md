# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

All tasks run via `mise`. The pre-commit hook runs `mise run check` automatically.

```bash
mise run lint        # ruff format + ruff check (pycodestyle, pyflakes, isort)
mise run typecheck   # ty check
mise run test        # pytest
mise run check       # all three above (required to pass before commit)

# Run a single test file or test by name
uv run --frozen --offline pytest tests/test_foo.py
uv run --frozen --offline pytest -k "test_name"
```

## Tech Stack

- **Python 3.12**, managed by `mise` / `uv`
- **pytest** for unit tests
- **syrupy** available for snapshot testing

## Project Workflow Rules

### Every Change is a Commit
- Make atomic commits for each logical change
- Write clear, descriptive commit messages
- Use conventional commits convention

### Test Coverage
- 100% coverage is enforced — `mise run test` will fail if coverage drops below 100%
- Add tests for every new file and feature
- **Exception:** `src/shop_in_dutch/ui.py` and `src/shop_in_dutch/screen.py` are excluded from coverage — these are thin curses wrappers. UI rendering is validated via syrupy snapshot tests using `FakeScreen` instead.

### Code Style
- Use ruff for formatting and linting (runs automatically via `mise run lint`)
- Use ty for type checking
- All functions must have type annotations

### Parallel Agents
When launching parallel agents for independent tasks, use `isolation: "worktree"` on the Task tool. This automatically creates an isolated git worktree as the agent's working directory, preventing file tool collisions with the main workspace. Without it, agents default to the main workspace cwd and will write to the wrong files.
