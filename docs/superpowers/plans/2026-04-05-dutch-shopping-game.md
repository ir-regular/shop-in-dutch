# Dutch Shopping Game Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a terminal-based Dutch vocabulary game where English speakers translate shopping lists and type prices in Dutch.

**Architecture:** Pure game logic (state, data, config, game functions) is fully tested at 100% coverage. A thin curses UI layer (screen.py, ui.py, __main__.py) is excluded from coverage and validated via FakeScreen snapshot tests using syrupy. All tasks follow TDD: write the failing test first.

**Tech Stack:** Python 3.12, curses (stdlib), pytest, syrupy (snapshots), ruff, ty, mise, uv

---

## Task Index

| File | Scope |
|------|-------|
| [tasks/01-foundation.md](../../../tasks/01-foundation.md) | Types, config, data layer, JSON vocabulary files |
| [tasks/02-game-logic.md](../../../tasks/02-game-logic.md) | Pure game functions: round generation, answer checking, scoring |
| [tasks/03-ui.md](../../../tasks/03-ui.md) | Screen protocol, FakeScreen, rendering functions, snapshot tests |
| [tasks/04-game-loop.md](../../../tasks/04-game-loop.md) | __main__.py game loop, mise run game |
| [tasks/05-levels-3-5.md](../../../tasks/05-levels-3-5.md) | No-hints reveal, cents pricing |
| [tasks/06-quantities-units.md](../../../tasks/06-quantities-units.md) | Level 4 quantities, level 5 unit phrases |

**Slice 1 (playable levels 1–2):** tasks 01–04
**Slice 2 (full game):** tasks 05–06
