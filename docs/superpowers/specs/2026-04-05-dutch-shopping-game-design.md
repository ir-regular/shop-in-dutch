# Dutch Shopping Game — Design Spec

**Date:** 2026-04-05

---

## Overview

A Python TUI (terminal user interface) game for English speakers learning Dutch. The player is shown a shopping list in English and a price list; they must translate each item into Dutch, then type the total price in Dutch words.

Runs via `mise run game` → `python -m shop_in_dutch` → `curses.wrapper`.
No pip dependencies beyond the stdlib — all tooling is dev-only.

---

## Scope

**Slice 1 (tasks 01–04):** Levels 1–2 — fully playable core loop.
**Slice 2 (tasks 05–06):** Levels 3–5 — no-hints, cents, quantities, unit phrases.

---

## Game Flow (Per Round)

1. Player selects categories on startup (space to toggle, enter to start).
2. A round is generated: shopping list (English) + price list (shopping items + distractors).
3. Player translates each shopping list item into Dutch, one at a time.
4. After each answer: inline feedback in the shopping list panel — `[✓]` for correct, `[✗ → appel]` for incorrect.
5. Running total (in euros) updates as items are correctly translated.
6. After all items, player types the total price in Dutch words (e.g. `drie euro vijftig`).
7. Game state updates; advancement predicate is checked.
8. If advancement is available, `Press . to advance to level N` appears.
9. Player presses Enter for next round or `.` to advance.

Answer matching: case-insensitive, diacritics-forgiving (NFD normalisation), exact otherwise.

---

## Difficulty Levels

```python
@dataclass
class LevelConfig:
    items: int             # shopping list size
    hints: bool            # price list shows Dutch (True) or English (False)
    min_price: Price       # minimum price per item
    max_price: Price       # maximum price per item
    max_total: Price       # cap on sum of shopping list prices
    use_quantities: bool   # e.g. "2x milk" / "2x melk" (level 4)
    use_units: bool        # e.g. "2 bottles of milk" / "twee flessen melk" (level 5)
```

The price list always shows up to `PRICE_LIST_SIZE = 10` items. It is populated with the shopping list items first, then filled with additional vocabulary items drawn from the word pool. This provides passive language immersion regardless of level — there is no concept of "distractors".

| Level | Items | Hints | Prices                     | Quantities | Units |
|-------|-------|-------|----------------------------|------------|-------|
| 1     | 2     | Yes   | €1–5 each, total ≤€5       | No         | No    |
| 2     | 3     | Yes   | €1–10 each, total ≤€20     | No         | No    |
| 3     | 3     | No*   | €1–10 each, total ≤€20     | No         | No    |
| 4     | 4     | No*   | ×€0.10 each, total ≤€20    | Yes        | No    |
| 5     | 5     | No*   | any cents each, total ≤€50 | Yes        | Yes   |

*On no-hint levels, the Dutch names of all price list items are revealed after the translation phase.

---

## Level Advancement

```python
TRANSLATIONS_NEEDED: dict[int, int | None] = {
    1: 20, 2: 20, 3: 20, 4: 20, 5: None
}

def can_advance(state: GameState) -> bool:
    needed = TRANSLATIONS_NEEDED.get(state.level)
    return needed is not None and state.correct_at_level >= needed
```

When `can_advance` returns `True`, `state.advance_available = True` is set and the prompt appears. The player may keep playing or press `.` to advance. Advancing resets `correct_at_level` and `words_seen_at_level`.

---

## Types

### `Price`

Stored as `(euros: int, cents: int)` — integer arithmetic throughout, no floats.

```python
@dataclass(frozen=True)
class Price:
    euros: int
    cents: int  # 0–99

    def __add__(self, other: Price) -> Price:
        total = self.euros * 100 + self.cents + other.euros * 100 + other.cents
        return Price(total // 100, total % 100)
```

### `GroceryItem`

```python
@dataclass(frozen=True)
class GroceryItem:
    english: str
    english_plural: str            # "strawberry" → "strawberries"
    dutch: str
    dutch_plural: str
    unit_english: str | None
    unit_english_plural: str | None  # "bunch" → "bunches"
    unit_dutch: str | None
    unit_dutch_plural: str | None
```

### `Phase`

```python
from enum import Enum

class Phase(Enum):
    TRANSLATING = "translating"
    TOTAL = "total"
    FEEDBACK = "feedback"
```

### `Round`

```python
@dataclass
class Round:
    shopping_list: list[GroceryItem]
    price_list: list[tuple[GroceryItem, Price]]  # shopping list items + extra vocabulary
    translations_given: dict[str, str]            # item.english → player answer
    correct: dict[str, bool]
    total_price: Price
    phase: Phase
```

### `GameState`

```python
@dataclass
class GameState:
    level: int = 1
    correct_at_level: int = 0
    total_correct: int = 0
    total_attempts: int = 0
    words_seen_at_level: set[str] = field(default_factory=set)
    current_round: Round | None = None
    advance_available: bool = False
```

---

## File Structure

```
src/shop_in_dutch/
├── __main__.py     # entry point: curses.wrapper(main) → run_game()
├── config.py       # LevelConfig instances, TRANSLATIONS_NEEDED, can_advance()
├── state.py        # Price, GroceryItem, Round, GameState
├── data.py         # load_categories(), load_numbers(), format_price_dutch(), normalise()
├── game.py         # generate_round(), check_answer(), record_answer(), check_total()
├── screen.py       # Screen protocol, CursesScreen, FakeScreen  [excluded from coverage]
├── ui.py           # draw_* rendering functions                  [excluded from coverage]
└── data/
    ├── numbers.json
    └── categories/
        ├── fruit.json
        ├── vegetables.json
        ├── dairy.json
        ├── meat_fish.json
        ├── bakery.json
        ├── cosmetics.json
        └── household.json

tasks/
├── 01-foundation.md
├── 02-game-logic.md
├── 03-ui.md
├── 04-game-loop.md
├── 05-levels-3-5.md
└── 06-quantities-units.md

tests/
├── test_data.py
├── test_game.py
├── test_config.py
├── test_state.py
└── snapshots/      # syrupy snapshot files
```

---

## Data Layer (`data.py`)

```python
def load_categories(data_dir: Path) -> dict[str, list[GroceryItem]]:
    """Scan data/categories/*.json, return {category_name: [GroceryItem, ...]}"""

def load_numbers(data_dir: Path) -> dict[int, str]:
    """Load data/numbers.json, return {0: "nul", 1: "een", ...}"""

def format_price_dutch(price: Price, numbers: dict[int, str]) -> str:
    """(Price(3, 50)) → "drie euro vijftig"
       (Price(0, 50)) → "vijftig cent"
       (Price(10, 0)) → "tien euro" """

def normalise(text: str) -> str:
    """Lowercase + strip + NFD decompose + drop combining characters.
       "Héllo " → "hello", "appèl" → "appel" """
```

### `data/categories/*.json` schema

```json
{
  "category": "fruit",
  "display_name": "Fruit",
  "items": [
    {
      "english": "strawberry",
      "english_plural": "strawberries",
      "dutch": "aardbei",
      "dutch_plural": "aardbeien",
      "unit_english": null,
      "unit_english_plural": null,
      "unit_dutch": null,
      "unit_dutch_plural": null
    }
  ]
}
```

Each category must contain enough items to fill the price list. With `PRICE_LIST_SIZE = 10` and up to 5 shopping list items at level 5, the pool across all selected categories must provide at least 10 items total.

### `data/numbers.json`

String keys `"0"`–`"100"`, Dutch word values. Loader converts to `dict[int, str]`.

---

## Game Logic (`game.py`)

All pure functions — no curses, no I/O.

```python
def generate_round(
    word_pool: list[GroceryItem],
    level: LevelConfig,
    numbers: dict[int, str],
    rng: random.Random,
) -> Round:
    """Pick items + distractors, assign prices, build Round."""

def check_answer(given: str, expected: str) -> bool:
    """Case-insensitive, diacritics-forgiving exact match."""
    return normalise(given) == normalise(expected)

def record_answer(state: GameState, item: GroceryItem, given: str) -> bool:
    """Check answer, update state, return correctness."""

def check_total(given: str, total: Price, numbers: dict[int, str]) -> bool:
    """Check player's Dutch price string against the computed total."""
```

`generate_round` accepts an explicit `rng: random.Random` so tests can pass a seeded instance for deterministic output.

---

## Screen Protocol & UI

### `screen.py` (excluded from coverage)

```python
class Screen(Protocol):
    def addstr(self, row: int, col: int, text: str, attr: int = 0) -> None: ...
    def getmaxyx(self) -> tuple[int, int]: ...
    def clear(self) -> None: ...

class CursesScreen:
    """Thin wrapper around curses stdscr."""

class FakeScreen:
    """2D char grid for tests."""
    def render(self) -> str: ...  # returns grid as string for syrupy snapshots
```

### `ui.py` (excluded from coverage)

```python
def draw_shopping_list(screen: Screen, round: Round, current_idx: int) -> None: ...
def draw_price_list(screen: Screen, round: Round, level: LevelConfig) -> None: ...
def draw_running_total(screen: Screen, total: Price) -> None: ...
def draw_input(screen: Screen, prompt: str, current_input: str) -> None: ...
def draw_progress(screen: Screen, state: GameState) -> None: ...
def draw_category_select(screen: Screen, categories: list[str], selected: set[str], cursor: int) -> None: ...
```

Colour (green/red) may be used as a secondary signal on top of text feedback — but text (`[✓]` / `[✗ → appel]`) is the primary indicator, making the game accessible to colourblind players.

### Snapshot testing

```python
def test_shopping_list_renders(snapshot):
    screen = FakeScreen(24, 80)
    draw_shopping_list(screen, round=..., current_idx=1)
    assert screen.render() == snapshot
```

Snapshots are stored in `tests/snapshots/` and updated with `pytest --snapshot-update` when UI changes are intentional.

---

## UI Layout (Target)

```
 Level 1                                          4/20 translations
┌─ Shopping List ──────────┐  ┌─ Prices ────────────────────┐
│ 1. milk      [✓]         │  │ melk ................ €2.00  │
│ 2. bread     [✗ → brood] │  │ brood ............... €1.00  │
│ 3. cheese    [ ]         │  │ kaas ................ €3.00  │
│                          │  │ appel ............... €1.00  │
│                          │  │ boter ............... €2.00  │
│                          │  │ rijst ............... €1.00  │
│                          │  │ ei .................. €1.00  │
└──────────────────────────┘  └─────────────────────────────┘
                Running total: €2.00

  Translate item 3: _

  Press . to advance to level 2
```

---

## Configuration (`config.py`)

Defines the 5 `LevelConfig` instances, `TRANSLATIONS_NEEDED`, and `can_advance()`. All tuning constants live here for easy adjustment.

---

## Entry Point

`__main__.py`:
```python
import curses
from shop_in_dutch.game import run_game
from shop_in_dutch.screen import CursesScreen

def main(stdscr: curses.window) -> None:
    curses.curs_set(0)
    curses.start_color()
    curses.init_pair(1, curses.COLOR_GREEN, curses.COLOR_BLACK)
    curses.init_pair(2, curses.COLOR_RED, curses.COLOR_BLACK)
    curses.init_pair(3, curses.COLOR_YELLOW, curses.COLOR_BLACK)
    run_game(CursesScreen(stdscr))

if __name__ == "__main__":
    curses.wrapper(main)
```

`.mise.toml` gains:
```toml
[tasks.game]
run = "uv run --frozen --offline python -m shop_in_dutch"
```

---

## Test Coverage

`pyproject.toml` excludes UI files:

```toml
[tool.coverage.run]
omit = ["src/shop_in_dutch/ui.py", "src/shop_in_dutch/screen.py"]
```

All other modules — `data.py`, `game.py`, `config.py`, `state.py` — require 100% coverage. UI rendering functions are tested via `FakeScreen` snapshots (not counted toward coverage threshold).

---

## Out of Scope

- Dutch → English direction
- Persistent progress / save state
- Spaced repetition
- Score history / statistics
- Sound effects
- Additional language pairs
