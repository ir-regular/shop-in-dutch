# Dutch Vocabulary Shopping Game — Project Plan

## Overview

A Python TUI (terminal user interface) game built with the `curses` standard library. The player is presented with a shopping list in English and a price list. They must translate each item into Dutch. The game has 5 difficulty levels that progressively introduce harder vocabulary, larger numbers, quantities, and unit words.

The direction is English → Dutch only for this prototype. The player always types in Dutch.

---

## Game Flow (Per Round)

1. Generate a shopping list (English) and a price list based on current level config.
2. Display both panels side by side on screen.
3. The player translates each shopping list item into Dutch, one at a time, by typing into an input field.
4. After each answer, show feedback: green for correct, red for incorrect (and show the correct answer).
5. On levels without hints, once all items are translated, reveal all distractors in Dutch — this provides passive language exposure.
6. Display a running total in euros for the translated items (no mental math required from the player).
7. The player types the total price in Dutch (e.g. "drie euro vijftig").
8. After the round, update the game state (correct count, words seen, etc.).
9. If the advancement predicate returns true, show "Press . to advance to level N" — this prompt persists until the player advances or starts a new round.
10. Press Enter or a key to start the next round. Press `.` to advance if available.

---

## Difficulty Levels

Level config is declarative. Each level is a dataclass:

```python
@dataclass
class LevelConfig:
    items: int            # number of shopping list items
    distractors: int      # number of extra items in the price list
    hints: bool           # price list shows Dutch (True) or English (False)
    min_price: float      # minimum price for a single item
    max_total: int        # cap on the sum of all item prices
    use_quantities: bool  # e.g. "2x milk"
    use_units: bool       # e.g. "twee flessen melk"
```

### Level 1
- 2 items, 5 distractors
- Price list shows Dutch words (hints=True)
- Whole euros only, prices 1–5, total ≤ 5
- No quantities, no units

### Level 2
- 3 items, 5 distractors
- Price list shows Dutch words (hints=True)
- Whole euros only, prices 1–10, total ≤ 20
- No quantities, no units

### Level 3
- 3 items, 5 distractors
- Price list shows English words (hints=False)
- After player finishes translating, reveal all price list items in Dutch
- Whole euros only, prices 1–10, total ≤ 20
- No quantities, no units

### Level 4
- 4 items, 6 distractors
- No hints, reveal distractors after translating
- Cents introduced (steps of €0.10), total ≤ 20
- Quantities added: shopping list shows "2x milk", player types "melk"
- No unit words yet

### Level 5
- 5 items, 6 distractors
- No hints, reveal distractors after translating
- Any cent values, total can be higher (up to ~50)
- Full unit phrases: shopping list shows "2 bottles of milk", player types "twee flessen melk"
- Introduces unit vocabulary (fles, krop, doos, bos, zak, pak, blik, stuk) and pluralisation

---

## Level Advancement

Advancement is controlled by an injectable predicate:

```python
def can_advance(state: GameState) -> bool:
```

The predicate receives the full game state and returns True if the player is ready.

### Initial implementation
- Track total successful translations at the current level.
- Threshold is configurable per level via a constant:

```python
TRANSLATIONS_NEEDED = {1: 20, 2: 20, 3: 20, 4: 20, 5: None}  # None = max level
```

- When the predicate returns True, set `state.advance_available = True`.
- Display "Press . to advance to level N" at the bottom of the screen.
- The player can keep playing at the current level or press `.` to advance.
- Advancing resets `correct_at_level` and `words_seen_at_level`.

### Future enhancements (not for initial build)
The predicate signature allows evolving to more sophisticated logic later, e.g. requiring minimum word coverage, accuracy thresholds, or spaced repetition criteria — without changing any other code.

---

## Architecture

### File structure

```
dutch_shopping_game/
├── main.py          # Entry point, curses.wrapper, top-level loop
├── config.py        # LevelConfig definitions, TRANSLATIONS_NEEDED, advancement predicate
├── state.py         # GameState and Round dataclasses
├── ui.py            # All curses rendering (panels, input, feedback, progress, category selection)
├── game.py          # Round generation, input handling, scoring, game loop logic
├── data.py          # Loads JSON data files, returns typed objects
├── data/
│   ├── numbers.json           # Number translations 0–100
│   └── categories/
│       ├── fruit.json
│       ├── vegetables.json
│       ├── dairy.json
│       ├── meat_fish.json
│       ├── bakery.json
│       ├── cosmetics.json
│       └── household.json
```

### `state.py`

```python
from dataclasses import dataclass, field

@dataclass
class Round:
    shopping_list: list        # items the player must translate
    price_list: list           # all items (shopping + distractors) with prices
    translations_given: dict   # item -> player's answer
    correct: dict              # item -> bool
    total_price: float         # sum of shopping list item prices
    phase: str                 # "translating" | "total" | "feedback"

@dataclass
class GameState:
    level: int = 1
    correct_at_level: int = 0
    total_correct: int = 0
    total_attempts: int = 0
    words_seen_at_level: set = field(default_factory=set)
    current_round: Round | None = None
    advance_available: bool = False
```

### `config.py`

- Define the 5 `LevelConfig` instances in a list/dict.
- Define `TRANSLATIONS_NEEDED` dict.
- Define `can_advance(state: GameState) -> bool`.
- Keep all tuning constants here for easy adjustment.

### `data.py`

Loads all JSON data files and returns typed objects. Replaces both `words.py` and `dutch.py`.

```python
def load_categories(data_dir: str) -> dict[str, list[GroceryItem]]
    """Scan data/categories/*.json, return {category_name: [GroceryItem, ...]}"""

def load_numbers(data_dir: str) -> dict[int, str]
    """Load data/numbers.json, return {0: "nul", 1: "een", ...}"""

def format_price_dutch(euros: int, cents: int, numbers: dict[int, str]) -> str
    """Compose Dutch price string from the numbers lookup.
    E.g. (3, 50) -> 'drie euro vijftig'
    Edge cases: (0, 50) -> 'vijftig cent', (10, 0) -> 'tien euro'"""
```

### `data/numbers.json`

Hardcoded number-to-Dutch mapping for 0–100:

```json
{
  "0": "nul",
  "1": "een",
  "2": "twee",
  ...
  "48": "achtenveertig",
  ...
  "100": "honderd"
}
```

Keys are strings (JSON doesn't allow integer keys). The loader converts them to int keys.

### `data/categories/*.json`

Each category file follows this schema:

```json
{
  "category": "fruit",
  "display_name": "Fruit",
  "items": [
    {
      "english": "apple",
      "dutch": "appel",
      "dutch_plural": "appels",
      "unit_english": null,
      "unit_dutch": null,
      "unit_dutch_plural": null
    },
    {
      "english": "banana",
      "dutch": "banaan",
      "dutch_plural": "bananen",
      "unit_english": "bunch",
      "unit_dutch": "tros",
      "unit_dutch_plural": "trossen"
    }
  ]
}
```

Each category should contain at least 10 items to ensure enough distractors at level 5 (5 items + 6 distractors = 11 needed).

Example categories and sample items:

**Fruit**: apple/appel, banana/banaan, orange/sinaasappel, grape/druif, pear/peer, strawberry/aardbei, lemon/citroen, mango/mango, pineapple/ananas, watermelon/watermeloen

**Vegetables**: potato/aardappel, carrot/wortel, lettuce/sla, tomato/tomaat, onion/ui, cucumber/komkommer, broccoli/broccoli, pepper/paprika, spinach/spinazie, mushroom/champignon

**Dairy**: milk/melk, cheese/kaas, butter/boter, yoghurt/yoghurt, cream/room, egg/ei, whipped cream/slagroom, cottage cheese/kwark, ice cream/ijs, custard/vla

**Meat & Fish**: chicken/kip, fish/vis, beef/rundvlees, pork/varkensvlees, salmon/zalm, shrimp/garnaal, sausage/worst, ham/ham, tuna/tonijn, mince/gehakt

**Bakery**: bread/brood, cake/taart, cookie/koekje, croissant/croissant, pie/taart, roll/broodje, baguette/stokbrood, pancake/pannenkoek, waffle/wafel, rusk/beschuit

**Cosmetics**: soap/zeep, shampoo/shampoo, toothpaste/tandpasta, toothbrush/tandenborstel, deodorant/deodorant, sunscreen/zonnebrand, comb/kam, razor/scheermesje, lotion/lotion, perfume/parfum

**Household**: towel/handdoek, candle/kaars, bin bag/vuilniszak, sponge/spons, detergent/wasmiddel, dishwashing liquid/afwasmiddel, toilet paper/toiletpapier, light bulb/gloeilamp, battery/batterij, tape/plakband

### Category selection screen

Before the game starts, the player sees a category selector:

```
Dutch Shopping Game

Select categories (space to toggle, enter to start):

  [x] Fruit
  [x] Vegetables
  [ ] Dairy
  [ ] Meat & Fish
  [ ] Bakery
  [ ] Cosmetics
  [ ] Household

At least one category must be selected.
```

Arrow keys to navigate, space to toggle, enter to start. The selected categories are pooled into a single word list for the session. This is handled in `ui.py` (rendering) and `game.py` (selection logic).

### `ui.py`

Responsible for all screen rendering. Key elements:

- **Left panel**: Shopping list (English). Each item shows status: pending, current (highlighted), correct (green), incorrect (red with correction).
- **Right panel**: Price list. Shows item names and prices. On hint levels, items are in Dutch. On no-hint levels, items are in English, then switch to Dutch after the translation phase.
- **Running total**: Displayed below or between the panels. Updates as items are correctly translated.
- **Input line**: At the bottom. Shows the current prompt and accepts typed input.
- **Progress indicator**: Small `14/20` display showing translations toward advancement.
- **Advance prompt**: "Press . to advance to level N" when available.
- **Level indicator**: Current level shown in a corner.

The UI module should expose functions like:
- `draw_panels(stdscr, round, level_config, game_state)`
- `draw_input(stdscr, prompt, current_input)`
- `draw_feedback(stdscr, correct, expected, given)`
- `draw_progress(stdscr, state)`

### `game.py`

Core game loop:

```
initialise curses
load JSON data files (numbers, categories)
show category selection screen
pool selected categories into word list
loop:
    generate a new round based on current level config and word pool
    for each item in shopping list:
        draw UI
        get player input
        check answer (case-insensitive, strip whitespace)
        update state
        show feedback
    if not hints level:
        reveal distractors in Dutch
    prompt for total price in Dutch
    check total answer
    show round summary
    check advancement predicate
    wait for keypress (Enter for next round, . to advance)
```

### `main.py`

Minimal entry point:

```python
import curses
from game import run_game

def main(stdscr):
    curses.curs_set(0)
    curses.start_color()
    curses.init_pair(1, curses.COLOR_GREEN, curses.COLOR_BLACK)
    curses.init_pair(2, curses.COLOR_RED, curses.COLOR_BLACK)
    curses.init_pair(3, curses.COLOR_YELLOW, curses.COLOR_BLACK)
    run_game(stdscr)

if __name__ == "__main__":
    curses.wrapper(main)
```

---

## UI Layout (Target)

```
 Level 1                                          4/20 translations
┌─ Shopping List ──────────┐  ┌─ Prices ────────────────────┐
│ 1. milk          [melk]  │  │ melk ................ €2.00  │
│ 2. bread         [    ]  │  │ brood ............... €1.00  │
│ 3. cheese              │  │ kaas ................ €3.00  │
│                          │  │ appel ............... €1.00  │
│                          │  │ boter ............... €2.00  │
│                          │  │ rijst ............... €1.00  │
│                          │  │ ei .................. €1.00  │
└──────────────────────────┘  └─────────────────────────────┘
                Running total: €2.00

  Translate item 2: _______

  Press . to advance to level 2
```

---

## Acceptance Criteria

- [ ] Game launches with `python main.py`, no pip dependencies required.
- [ ] All vocabulary and number data is loaded from JSON files (no hardcoded word lists in Python).
- [ ] Category selection screen lets the player toggle categories with space and start with enter.
- [ ] At least one category must be selected before starting.
- [ ] Two-panel layout renders cleanly in an 80×24 terminal.
- [ ] Player can type Dutch translations and receive immediate feedback.
- [ ] Correct answers appear green, incorrect appear red with the expected answer shown.
- [ ] Running total updates as items are translated correctly.
- [ ] Player is prompted to type the total in Dutch after translating all items.
- [ ] On no-hint levels, distractors are revealed in Dutch after the translation phase.
- [ ] Progress toward advancement is displayed (e.g. "14/20").
- [ ] Advancement prompt appears when predicate returns True.
- [ ] Player can press `.` to advance or continue playing.
- [ ] All 5 levels are playable with appropriate difficulty scaling.
- [ ] Level 4 introduces quantities (e.g. "2x milk").
- [ ] Level 5 introduces full unit phrases (e.g. "twee flessen melk").
- [ ] Price-to-Dutch formatting uses the numbers.json lookup (handles 0–100 and euro/cent).
- [ ] Game handles terminal resize gracefully (or shows a "terminal too small" message).
- [ ] New categories can be added by dropping a JSON file into data/categories/ with no code changes.

---

## Out of Scope (Future Work)

- Dutch → English direction
- Persistent progress / save state
- Spaced repetition algorithm for word selection
- Sound effects
- Score history / statistics screen
- Additional language pairs beyond English/Dutch
