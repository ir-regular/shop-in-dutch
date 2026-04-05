# Task 01: Foundation

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Establish all domain types, level config, and the data layer (JSON loading, price formatting, answer normalisation). No curses, no game loop — pure Python, 100% tested.

**Architecture:** `state.py` holds all domain types. `config.py` holds level config and advancement logic. `data.py` loads JSON files and provides pure utility functions. JSON data files live under `src/shop_in_dutch/data/`.

**Tech Stack:** Python 3.12, dataclasses, enum, unicodedata, pathlib, json, pytest

---

## Files

- Create: `src/shop_in_dutch/state.py`
- Create: `src/shop_in_dutch/config.py`
- Create: `src/shop_in_dutch/data.py`
- Create: `src/shop_in_dutch/data/numbers.json`
- Create: `src/shop_in_dutch/data/categories/fruit.json`
- Create: `src/shop_in_dutch/data/categories/vegetables.json`
- Create: `src/shop_in_dutch/data/categories/dairy.json`
- Create: `src/shop_in_dutch/data/categories/meat_fish.json`
- Create: `src/shop_in_dutch/data/categories/bakery.json`
- Create: `src/shop_in_dutch/data/categories/cosmetics.json`
- Create: `src/shop_in_dutch/data/categories/household.json`
- Create: `tests/test_state.py`
- Create: `tests/test_config.py`
- Create: `tests/test_data.py`
- Modify: `pyproject.toml` (add coverage omit for ui.py, screen.py, __main__.py)

---

## Step 1: Configure coverage exclusions

Modify `pyproject.toml` — add `omit` to `[tool.coverage.run]`:

```toml
[tool.coverage.run]
branch = true
omit = [
    "src/shop_in_dutch/ui.py",
    "src/shop_in_dutch/screen.py",
    "src/shop_in_dutch/__main__.py",
]
```

- [ ] Make this edit to `pyproject.toml`

---

## Step 2: Write failing tests for `Price`

- [ ] Create `tests/test_state.py`:

```python
from shop_in_dutch.state import GameState, GroceryItem, Phase, Price, Round


def test_price_add_whole_euros() -> None:
    assert Price(1, 0) + Price(2, 0) == Price(3, 0)


def test_price_add_carries_cents() -> None:
    assert Price(1, 50) + Price(1, 75) == Price(3, 25)


def test_price_add_identity() -> None:
    assert Price(0, 0) + Price(3, 50) == Price(3, 50)


def test_price_sum_via_start() -> None:
    prices = [Price(1, 0), Price(2, 50), Price(0, 75)]
    assert sum(prices, start=Price(0, 0)) == Price(4, 25)


def test_price_frozen() -> None:
    p = Price(1, 0)
    try:
        p.euros = 2  # type: ignore[misc]
        assert False, "should have raised"
    except Exception:
        pass


def test_phase_members() -> None:
    assert Phase.TRANSLATING.value == "translating"
    assert Phase.TOTAL.value == "total"
    assert Phase.FEEDBACK.value == "feedback"


def test_grocery_item_frozen() -> None:
    item = GroceryItem(
        english="apple",
        english_plural="apples",
        dutch="appel",
        dutch_plural="appels",
        unit_english=None,
        unit_english_plural=None,
        unit_dutch=None,
        unit_dutch_plural=None,
    )
    try:
        item.english = "pear"  # type: ignore[misc]
        assert False, "should have raised"
    except Exception:
        pass


def test_round_defaults() -> None:
    item = GroceryItem(
        english="apple",
        english_plural="apples",
        dutch="appel",
        dutch_plural="appels",
        unit_english=None,
        unit_english_plural=None,
        unit_dutch=None,
        unit_dutch_plural=None,
    )
    r = Round(
        shopping_list=[item],
        price_list=[(item, Price(1, 0))],
        translations_given={},
        correct={},
        total_price=Price(1, 0),
        phase=Phase.TRANSLATING,
    )
    assert r.phase == Phase.TRANSLATING
    assert r.total_price == Price(1, 0)


def test_game_state_defaults() -> None:
    state = GameState()
    assert state.level == 1
    assert state.correct_at_level == 0
    assert state.advance_available is False
    assert state.current_round is None
```

- [ ] Run: `uv run --frozen --offline pytest tests/test_state.py -v`
- [ ] Confirm: FAIL with `ModuleNotFoundError` or `ImportError`

---

## Step 3: Implement `state.py`

- [ ] Create `src/shop_in_dutch/state.py`:

```python
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


@dataclass(frozen=True)
class Price:
    euros: int
    cents: int  # 0–99

    def __add__(self, other: Price) -> Price:
        total = self.euros * 100 + self.cents + other.euros * 100 + other.cents
        return Price(total // 100, total % 100)


@dataclass(frozen=True)
class GroceryItem:
    english: str
    english_plural: str
    dutch: str
    dutch_plural: str
    unit_english: str | None
    unit_english_plural: str | None
    unit_dutch: str | None
    unit_dutch_plural: str | None


class Phase(Enum):
    TRANSLATING = "translating"
    TOTAL = "total"
    FEEDBACK = "feedback"


@dataclass
class Round:
    shopping_list: list[GroceryItem]
    price_list: list[tuple[GroceryItem, Price]]
    translations_given: dict[str, str]
    correct: dict[str, bool]
    total_price: Price
    phase: Phase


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

- [ ] Run: `uv run --frozen --offline pytest tests/test_state.py -v`
- [ ] Confirm: all PASS
- [ ] Run: `mise run check`
- [ ] Confirm: all PASS

- [ ] Commit:
```bash
git add src/shop_in_dutch/state.py tests/test_state.py pyproject.toml
git commit -m "feat: add domain types (Price, GroceryItem, Phase, Round, GameState)"
```

---

## Step 4: Write failing tests for `can_advance`

- [ ] Create `tests/test_config.py`:

```python
from shop_in_dutch.config import LEVEL_CONFIGS, PRICE_LIST_SIZE, TRANSLATIONS_NEEDED, can_advance
from shop_in_dutch.state import GameState


def test_cannot_advance_below_threshold() -> None:
    state = GameState(level=1, correct_at_level=19)
    assert can_advance(state) is False


def test_can_advance_at_threshold() -> None:
    state = GameState(level=1, correct_at_level=20)
    assert can_advance(state) is True


def test_can_advance_above_threshold() -> None:
    state = GameState(level=2, correct_at_level=25)
    assert can_advance(state) is True


def test_cannot_advance_at_max_level() -> None:
    state = GameState(level=5, correct_at_level=999)
    assert can_advance(state) is False


def test_translations_needed_has_all_levels() -> None:
    assert set(TRANSLATIONS_NEEDED.keys()) == {1, 2, 3, 4, 5}
    assert TRANSLATIONS_NEEDED[5] is None


def test_level_configs_has_all_levels() -> None:
    assert set(LEVEL_CONFIGS.keys()) == {1, 2, 3, 4, 5}


def test_level_1_has_hints() -> None:
    assert LEVEL_CONFIGS[1].hints is True


def test_level_2_has_hints() -> None:
    assert LEVEL_CONFIGS[2].hints is True


def test_level_3_no_hints() -> None:
    assert LEVEL_CONFIGS[3].hints is False


def test_price_list_size_is_positive() -> None:
    assert PRICE_LIST_SIZE > 0
```

- [ ] Run: `uv run --frozen --offline pytest tests/test_config.py -v`
- [ ] Confirm: FAIL with `ModuleNotFoundError`

---

## Step 5: Implement `config.py`

- [ ] Create `src/shop_in_dutch/config.py`:

```python
from dataclasses import dataclass

from shop_in_dutch.state import GameState, Price

PRICE_LIST_SIZE: int = 10


@dataclass
class LevelConfig:
    items: int
    hints: bool
    min_price: Price
    max_price: Price
    max_total: Price
    use_quantities: bool
    use_units: bool


LEVEL_CONFIGS: dict[int, LevelConfig] = {
    1: LevelConfig(
        items=2,
        hints=True,
        min_price=Price(1, 0),
        max_price=Price(5, 0),
        max_total=Price(5, 0),
        use_quantities=False,
        use_units=False,
    ),
    2: LevelConfig(
        items=3,
        hints=True,
        min_price=Price(1, 0),
        max_price=Price(10, 0),
        max_total=Price(20, 0),
        use_quantities=False,
        use_units=False,
    ),
    3: LevelConfig(
        items=3,
        hints=False,
        min_price=Price(1, 0),
        max_price=Price(10, 0),
        max_total=Price(20, 0),
        use_quantities=False,
        use_units=False,
    ),
    4: LevelConfig(
        items=4,
        hints=False,
        min_price=Price(1, 0),
        max_price=Price(10, 0),
        max_total=Price(20, 0),
        use_quantities=True,
        use_units=False,
    ),
    5: LevelConfig(
        items=5,
        hints=False,
        min_price=Price(1, 0),
        max_price=Price(10, 0),
        max_total=Price(50, 0),
        use_quantities=True,
        use_units=True,
    ),
}

TRANSLATIONS_NEEDED: dict[int, int | None] = {
    1: 20,
    2: 20,
    3: 20,
    4: 20,
    5: None,
}


def can_advance(state: GameState) -> bool:
    needed = TRANSLATIONS_NEEDED.get(state.level)
    return needed is not None and state.correct_at_level >= needed
```

- [ ] Run: `uv run --frozen --offline pytest tests/test_config.py -v`
- [ ] Confirm: all PASS
- [ ] Run: `mise run check`
- [ ] Confirm: all PASS

- [ ] Commit:
```bash
git add src/shop_in_dutch/config.py tests/test_config.py
git commit -m "feat: add level config and advancement predicate"
```

---

## Step 6: Write failing tests for `data.py`

- [ ] Create `tests/test_data.py`:

```python
from pathlib import Path

import pytest

from shop_in_dutch.data import format_price_dutch, load_categories, load_numbers, normalise
from shop_in_dutch.state import Price

# Use the bundled data directory for integration-style tests
DATA_DIR = Path(__file__).parent.parent / "src" / "shop_in_dutch" / "data"


# --- normalise ---

def test_normalise_strips_whitespace() -> None:
    assert normalise("  appel  ") == "appel"


def test_normalise_lowercases() -> None:
    assert normalise("Appel") == "appel"


def test_normalise_strips_diacritics() -> None:
    assert normalise("appèl") == "appel"
    assert normalise("Héllo") == "hello"
    assert normalise("één") == "een"


def test_normalise_combined() -> None:
    assert normalise("  Drieëntwintig  ") == "drieentwintig"


# --- format_price_dutch ---

NUMBERS: dict[int, str] = {
    0: "nul",
    1: "één",
    2: "twee",
    3: "drie",
    10: "tien",
    15: "vijftien",
    50: "vijftig",
    75: "vijfenzeventig",
}


def test_format_whole_euros() -> None:
    assert format_price_dutch(Price(3, 0), NUMBERS) == "drie euro"


def test_format_euros_and_cents() -> None:
    assert format_price_dutch(Price(3, 50), NUMBERS) == "drie euro vijftig"


def test_format_cents_only() -> None:
    assert format_price_dutch(Price(0, 50), NUMBERS) == "vijftig cent"


def test_format_one_euro() -> None:
    assert format_price_dutch(Price(1, 0), NUMBERS) == "één euro"


def test_format_euros_and_nonzero_cents() -> None:
    assert format_price_dutch(Price(2, 75), NUMBERS) == "twee euro vijfenzeventig"


# --- load_numbers ---

def test_load_numbers_returns_int_keys() -> None:
    numbers = load_numbers(DATA_DIR)
    assert isinstance(next(iter(numbers)), int)


def test_load_numbers_has_zero_to_hundred() -> None:
    numbers = load_numbers(DATA_DIR)
    assert set(range(101)).issubset(numbers.keys())


def test_load_numbers_spot_checks() -> None:
    numbers = load_numbers(DATA_DIR)
    assert numbers[0] == "nul"
    assert numbers[1] == "één"
    assert numbers[10] == "tien"
    assert numbers[20] == "twintig"
    assert numbers[100] == "honderd"


# --- load_categories ---

def test_load_categories_returns_all_categories() -> None:
    cats = load_categories(DATA_DIR)
    assert "fruit" in cats
    assert "vegetables" in cats
    assert "dairy" in cats
    assert "meat_fish" in cats
    assert "bakery" in cats
    assert "cosmetics" in cats
    assert "household" in cats


def test_load_categories_items_have_required_fields() -> None:
    cats = load_categories(DATA_DIR)
    item = cats["fruit"][0]
    assert item.english
    assert item.english_plural
    assert item.dutch
    assert item.dutch_plural


def test_load_categories_each_has_enough_items() -> None:
    cats = load_categories(DATA_DIR)
    for name, items in cats.items():
        assert len(items) >= 10, f"{name} has only {len(items)} items"


def test_load_display_names_returns_correct_names() -> None:
    from shop_in_dutch.data import load_display_names
    names = load_display_names(DATA_DIR)
    assert names["fruit"] == "Fruit"
    assert names["meat_fish"] == "Meat & Fish"
    assert names["household"] == "Household"
```

- [ ] Run: `uv run --frozen --offline pytest tests/test_data.py -v`
- [ ] Confirm: FAIL with `ModuleNotFoundError`

---

## Step 7: Create `numbers.json`

- [ ] Create `src/shop_in_dutch/data/numbers.json`:

```json
{
  "0": "nul",
  "1": "één",
  "2": "twee",
  "3": "drie",
  "4": "vier",
  "5": "vijf",
  "6": "zes",
  "7": "zeven",
  "8": "acht",
  "9": "negen",
  "10": "tien",
  "11": "elf",
  "12": "twaalf",
  "13": "dertien",
  "14": "veertien",
  "15": "vijftien",
  "16": "zestien",
  "17": "zeventien",
  "18": "achttien",
  "19": "negentien",
  "20": "twintig",
  "21": "eenentwintig",
  "22": "tweeëntwintig",
  "23": "drieëntwintig",
  "24": "vierentwintig",
  "25": "vijfentwintig",
  "26": "zesentwintig",
  "27": "zevenentwintig",
  "28": "achtentwintig",
  "29": "negenentwintig",
  "30": "dertig",
  "31": "eenendertig",
  "32": "tweeëndertig",
  "33": "drieëndertig",
  "34": "vierendertig",
  "35": "vijfendertig",
  "36": "zesendertig",
  "37": "zevenendertig",
  "38": "achtendertig",
  "39": "negenendertig",
  "40": "veertig",
  "41": "eenenveertig",
  "42": "tweeënveertig",
  "43": "drieënveertig",
  "44": "vierenveertig",
  "45": "vijfenveertig",
  "46": "zesenveertig",
  "47": "zevenenveertig",
  "48": "achtenveertig",
  "49": "negenenveertig",
  "50": "vijftig",
  "51": "eenenvijftig",
  "52": "tweeënvijftig",
  "53": "drieënvijftig",
  "54": "vierenvijftig",
  "55": "vijfenvijftig",
  "56": "zesenvijftig",
  "57": "zevenenvijftig",
  "58": "achtenvijftig",
  "59": "negenenvijftig",
  "60": "zestig",
  "61": "eenenzestig",
  "62": "tweeënzestig",
  "63": "drieënzestig",
  "64": "vierenzestig",
  "65": "vijfenzestig",
  "66": "zesenzestig",
  "67": "zevenenzestig",
  "68": "achtenzestig",
  "69": "negenenzestig",
  "70": "zeventig",
  "71": "eenenzeventig",
  "72": "tweeënzeventig",
  "73": "drieënzeventig",
  "74": "vierenzeventig",
  "75": "vijfenzeventig",
  "76": "zesenzeventig",
  "77": "zevenenzeventig",
  "78": "achtenzeventig",
  "79": "negenenzeventig",
  "80": "tachtig",
  "81": "eenentachtig",
  "82": "tweeëntachtig",
  "83": "drieëntachtig",
  "84": "vierentachtig",
  "85": "vijfentachtig",
  "86": "zesentachtig",
  "87": "zevenentachtig",
  "88": "achtentachtig",
  "89": "negenentachtig",
  "90": "negentig",
  "91": "eenennegentig",
  "92": "tweeënnegentig",
  "93": "drieënnegentig",
  "94": "vierennegentig",
  "95": "vijfennegentig",
  "96": "zesennegentig",
  "97": "zevenennegentig",
  "98": "achtennegentig",
  "99": "negenennegentig",
  "100": "honderd"
}
```

---

## Step 8: Create category JSON files

- [ ] Create `src/shop_in_dutch/data/categories/fruit.json`:

```json
{
  "category": "fruit",
  "display_name": "Fruit",
  "items": [
    {"english": "apple", "english_plural": "apples", "dutch": "appel", "dutch_plural": "appels", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "banana", "english_plural": "bananas", "dutch": "banaan", "dutch_plural": "bananen", "unit_english": "bunch", "unit_english_plural": "bunches", "unit_dutch": "tros", "unit_dutch_plural": "trossen"},
    {"english": "orange", "english_plural": "oranges", "dutch": "sinaasappel", "dutch_plural": "sinaasappels", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "grape", "english_plural": "grapes", "dutch": "druif", "dutch_plural": "druiven", "unit_english": "bunch", "unit_english_plural": "bunches", "unit_dutch": "tros", "unit_dutch_plural": "trossen"},
    {"english": "pear", "english_plural": "pears", "dutch": "peer", "dutch_plural": "peren", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "strawberry", "english_plural": "strawberries", "dutch": "aardbei", "dutch_plural": "aardbeien", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "lemon", "english_plural": "lemons", "dutch": "citroen", "dutch_plural": "citroenen", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "mango", "english_plural": "mangoes", "dutch": "mango", "dutch_plural": "mango's", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "pineapple", "english_plural": "pineapples", "dutch": "ananas", "dutch_plural": "ananassen", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "watermelon", "english_plural": "watermelons", "dutch": "watermeloen", "dutch_plural": "watermeloenen", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "peach", "english_plural": "peaches", "dutch": "perzik", "dutch_plural": "perziken", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null}
  ]
}
```

- [ ] Create `src/shop_in_dutch/data/categories/vegetables.json`:

```json
{
  "category": "vegetables",
  "display_name": "Vegetables",
  "items": [
    {"english": "potato", "english_plural": "potatoes", "dutch": "aardappel", "dutch_plural": "aardappels", "unit_english": "bag", "unit_english_plural": "bags", "unit_dutch": "zak", "unit_dutch_plural": "zakken"},
    {"english": "carrot", "english_plural": "carrots", "dutch": "wortel", "dutch_plural": "wortels", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "lettuce", "english_plural": "lettuces", "dutch": "sla", "dutch_plural": "slakoppen", "unit_english": "head", "unit_english_plural": "heads", "unit_dutch": "krop", "unit_dutch_plural": "kroppen"},
    {"english": "tomato", "english_plural": "tomatoes", "dutch": "tomaat", "dutch_plural": "tomaten", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "onion", "english_plural": "onions", "dutch": "ui", "dutch_plural": "uien", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "cucumber", "english_plural": "cucumbers", "dutch": "komkommer", "dutch_plural": "komkommers", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "broccoli", "english_plural": "broccoli", "dutch": "broccoli", "dutch_plural": "broccoli", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "pepper", "english_plural": "peppers", "dutch": "paprika", "dutch_plural": "paprika's", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "spinach", "english_plural": "spinach", "dutch": "spinazie", "dutch_plural": "spinazie", "unit_english": "bag", "unit_english_plural": "bags", "unit_dutch": "zak", "unit_dutch_plural": "zakken"},
    {"english": "mushroom", "english_plural": "mushrooms", "dutch": "champignon", "dutch_plural": "champignons", "unit_english": "box", "unit_english_plural": "boxes", "unit_dutch": "doos", "unit_dutch_plural": "dozen"},
    {"english": "garlic", "english_plural": "garlic", "dutch": "knoflook", "dutch_plural": "knoflook", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null}
  ]
}
```

- [ ] Create `src/shop_in_dutch/data/categories/dairy.json`:

```json
{
  "category": "dairy",
  "display_name": "Dairy",
  "items": [
    {"english": "milk", "english_plural": "milk", "dutch": "melk", "dutch_plural": "melk", "unit_english": "bottle", "unit_english_plural": "bottles", "unit_dutch": "fles", "unit_dutch_plural": "flessen"},
    {"english": "cheese", "english_plural": "cheese", "dutch": "kaas", "dutch_plural": "kaas", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "butter", "english_plural": "butter", "dutch": "boter", "dutch_plural": "boter", "unit_english": "pack", "unit_english_plural": "packs", "unit_dutch": "pak", "unit_dutch_plural": "pakken"},
    {"english": "yoghurt", "english_plural": "yoghurt", "dutch": "yoghurt", "dutch_plural": "yoghurt", "unit_english": "pot", "unit_english_plural": "pots", "unit_dutch": "pot", "unit_dutch_plural": "potten"},
    {"english": "cream", "english_plural": "cream", "dutch": "room", "dutch_plural": "room", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "egg", "english_plural": "eggs", "dutch": "ei", "dutch_plural": "eieren", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "whipped cream", "english_plural": "whipped cream", "dutch": "slagroom", "dutch_plural": "slagroom", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "cottage cheese", "english_plural": "cottage cheese", "dutch": "kwark", "dutch_plural": "kwark", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "ice cream", "english_plural": "ice cream", "dutch": "ijs", "dutch_plural": "ijs", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "custard", "english_plural": "custard", "dutch": "vla", "dutch_plural": "vla", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "sour cream", "english_plural": "sour cream", "dutch": "zure room", "dutch_plural": "zure room", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null}
  ]
}
```

- [ ] Create `src/shop_in_dutch/data/categories/meat_fish.json`:

```json
{
  "category": "meat_fish",
  "display_name": "Meat & Fish",
  "items": [
    {"english": "chicken", "english_plural": "chicken", "dutch": "kip", "dutch_plural": "kip", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "fish", "english_plural": "fish", "dutch": "vis", "dutch_plural": "vissen", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "beef", "english_plural": "beef", "dutch": "rundvlees", "dutch_plural": "rundvlees", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "pork", "english_plural": "pork", "dutch": "varkensvlees", "dutch_plural": "varkensvlees", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "salmon", "english_plural": "salmon", "dutch": "zalm", "dutch_plural": "zalm", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "shrimp", "english_plural": "shrimp", "dutch": "garnaal", "dutch_plural": "garnalen", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "sausage", "english_plural": "sausages", "dutch": "worst", "dutch_plural": "worsten", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "ham", "english_plural": "ham", "dutch": "ham", "dutch_plural": "ham", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "tuna", "english_plural": "tuna", "dutch": "tonijn", "dutch_plural": "tonijn", "unit_english": "tin", "unit_english_plural": "tins", "unit_dutch": "blik", "unit_dutch_plural": "blikken"},
    {"english": "mince", "english_plural": "mince", "dutch": "gehakt", "dutch_plural": "gehakt", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "cod", "english_plural": "cod", "dutch": "kabeljauw", "dutch_plural": "kabeljauw", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null}
  ]
}
```

- [ ] Create `src/shop_in_dutch/data/categories/bakery.json`:

```json
{
  "category": "bakery",
  "display_name": "Bakery",
  "items": [
    {"english": "bread", "english_plural": "bread", "dutch": "brood", "dutch_plural": "broden", "unit_english": "loaf", "unit_english_plural": "loaves", "unit_dutch": "brood", "unit_dutch_plural": "broden"},
    {"english": "roll", "english_plural": "rolls", "dutch": "broodje", "dutch_plural": "broodjes", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "croissant", "english_plural": "croissants", "dutch": "croissant", "dutch_plural": "croissants", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "cookie", "english_plural": "cookies", "dutch": "koekje", "dutch_plural": "koekjes", "unit_english": "pack", "unit_english_plural": "packs", "unit_dutch": "pak", "unit_dutch_plural": "pakken"},
    {"english": "baguette", "english_plural": "baguettes", "dutch": "stokbrood", "dutch_plural": "stokbroden", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "pancake", "english_plural": "pancakes", "dutch": "pannenkoek", "dutch_plural": "pannenkoeken", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "waffle", "english_plural": "waffles", "dutch": "wafel", "dutch_plural": "wafels", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "rusk", "english_plural": "rusks", "dutch": "beschuit", "dutch_plural": "beschuiten", "unit_english": "pack", "unit_english_plural": "packs", "unit_dutch": "pak", "unit_dutch_plural": "pakken"},
    {"english": "cake", "english_plural": "cakes", "dutch": "taart", "dutch_plural": "taarten", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "muffin", "english_plural": "muffins", "dutch": "muffin", "dutch_plural": "muffins", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "pie", "english_plural": "pies", "dutch": "vlaai", "dutch_plural": "vlaaien", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null}
  ]
}
```

- [ ] Create `src/shop_in_dutch/data/categories/cosmetics.json`:

```json
{
  "category": "cosmetics",
  "display_name": "Cosmetics",
  "items": [
    {"english": "soap", "english_plural": "soap", "dutch": "zeep", "dutch_plural": "zeep", "unit_english": "bar", "unit_english_plural": "bars", "unit_dutch": "stuk", "unit_dutch_plural": "stukken"},
    {"english": "shampoo", "english_plural": "shampoo", "dutch": "shampoo", "dutch_plural": "shampoo", "unit_english": "bottle", "unit_english_plural": "bottles", "unit_dutch": "fles", "unit_dutch_plural": "flessen"},
    {"english": "toothpaste", "english_plural": "toothpaste", "dutch": "tandpasta", "dutch_plural": "tandpasta", "unit_english": "tube", "unit_english_plural": "tubes", "unit_dutch": "tube", "unit_dutch_plural": "tubes"},
    {"english": "toothbrush", "english_plural": "toothbrushes", "dutch": "tandenborstel", "dutch_plural": "tandenborstels", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "deodorant", "english_plural": "deodorant", "dutch": "deodorant", "dutch_plural": "deodorant", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "sunscreen", "english_plural": "sunscreen", "dutch": "zonnebrand", "dutch_plural": "zonnebrand", "unit_english": "bottle", "unit_english_plural": "bottles", "unit_dutch": "fles", "unit_dutch_plural": "flessen"},
    {"english": "comb", "english_plural": "combs", "dutch": "kam", "dutch_plural": "kammen", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "razor", "english_plural": "razors", "dutch": "scheermesje", "dutch_plural": "scheermesjes", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "lotion", "english_plural": "lotion", "dutch": "lotion", "dutch_plural": "lotion", "unit_english": "bottle", "unit_english_plural": "bottles", "unit_dutch": "fles", "unit_dutch_plural": "flessen"},
    {"english": "perfume", "english_plural": "perfume", "dutch": "parfum", "dutch_plural": "parfum", "unit_english": "bottle", "unit_english_plural": "bottles", "unit_dutch": "fles", "unit_dutch_plural": "flessen"},
    {"english": "conditioner", "english_plural": "conditioner", "dutch": "conditioner", "dutch_plural": "conditioner", "unit_english": "bottle", "unit_english_plural": "bottles", "unit_dutch": "fles", "unit_dutch_plural": "flessen"}
  ]
}
```

- [ ] Create `src/shop_in_dutch/data/categories/household.json`:

```json
{
  "category": "household",
  "display_name": "Household",
  "items": [
    {"english": "towel", "english_plural": "towels", "dutch": "handdoek", "dutch_plural": "handdoeken", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "candle", "english_plural": "candles", "dutch": "kaars", "dutch_plural": "kaarsen", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "bin bag", "english_plural": "bin bags", "dutch": "vuilniszak", "dutch_plural": "vuilniszakken", "unit_english": "pack", "unit_english_plural": "packs", "unit_dutch": "pak", "unit_dutch_plural": "pakken"},
    {"english": "sponge", "english_plural": "sponges", "dutch": "spons", "dutch_plural": "sponzen", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "detergent", "english_plural": "detergent", "dutch": "wasmiddel", "dutch_plural": "wasmiddel", "unit_english": "bottle", "unit_english_plural": "bottles", "unit_dutch": "fles", "unit_dutch_plural": "flessen"},
    {"english": "dishwashing liquid", "english_plural": "dishwashing liquid", "dutch": "afwasmiddel", "dutch_plural": "afwasmiddel", "unit_english": "bottle", "unit_english_plural": "bottles", "unit_dutch": "fles", "unit_dutch_plural": "flessen"},
    {"english": "toilet paper", "english_plural": "toilet paper", "dutch": "toiletpapier", "dutch_plural": "toiletpapier", "unit_english": "roll", "unit_english_plural": "rolls", "unit_dutch": "rol", "unit_dutch_plural": "rollen"},
    {"english": "light bulb", "english_plural": "light bulbs", "dutch": "gloeilamp", "dutch_plural": "gloeilampen", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null},
    {"english": "battery", "english_plural": "batteries", "dutch": "batterij", "dutch_plural": "batterijen", "unit_english": "pack", "unit_english_plural": "packs", "unit_dutch": "pak", "unit_dutch_plural": "pakken"},
    {"english": "tape", "english_plural": "tape", "dutch": "plakband", "dutch_plural": "plakband", "unit_english": "roll", "unit_english_plural": "rolls", "unit_dutch": "rol", "unit_dutch_plural": "rollen"},
    {"english": "bin", "english_plural": "bins", "dutch": "prullenbak", "dutch_plural": "prullenbakken", "unit_english": null, "unit_english_plural": null, "unit_dutch": null, "unit_dutch_plural": null}
  ]
}
```

---

## Step 9: Implement `data.py`

- [ ] Create `src/shop_in_dutch/data.py`:

```python
from __future__ import annotations

import json
import unicodedata
from pathlib import Path

from shop_in_dutch.state import GroceryItem, Price

DATA_DIR = Path(__file__).parent / "data"


def normalise(text: str) -> str:
    """Lowercase, strip whitespace, remove diacritics (NFD decomposition)."""
    text = text.strip().lower()
    text = unicodedata.normalize("NFD", text)
    return "".join(c for c in text if unicodedata.category(c) != "Mn")


def format_price_dutch(price: Price, numbers: dict[int, str]) -> str:
    """Format a Price as a Dutch words string.

    Examples:
        Price(3, 50) -> "drie euro vijftig"
        Price(0, 50) -> "vijftig cent"
        Price(10, 0) -> "tien euro"
    """
    if price.euros == 0:
        return f"{numbers[price.cents]} cent"
    if price.cents == 0:
        return f"{numbers[price.euros]} euro"
    return f"{numbers[price.euros]} euro {numbers[price.cents]}"


def load_numbers(data_dir: Path = DATA_DIR) -> dict[int, str]:
    """Load numbers.json, return {0: "nul", 1: "één", ...}."""
    path = data_dir / "numbers.json"
    raw: dict[str, str] = json.loads(path.read_text(encoding="utf-8"))
    return {int(k): v for k, v in raw.items()}


def load_categories(data_dir: Path = DATA_DIR) -> dict[str, list[GroceryItem]]:
    """Scan data/categories/*.json, return {category_name: [GroceryItem, ...]}."""
    categories: dict[str, list[GroceryItem]] = {}
    cat_dir = data_dir / "categories"
    for path in sorted(cat_dir.glob("*.json")):
        raw = json.loads(path.read_text(encoding="utf-8"))
        category_name: str = raw["category"]
        items = [
            GroceryItem(
                english=item["english"],
                english_plural=item["english_plural"],
                dutch=item["dutch"],
                dutch_plural=item["dutch_plural"],
                unit_english=item["unit_english"],
                unit_english_plural=item["unit_english_plural"],
                unit_dutch=item["unit_dutch"],
                unit_dutch_plural=item["unit_dutch_plural"],
            )
            for item in raw["items"]
        ]
        categories[category_name] = items
    return categories


def load_display_names(data_dir: Path = DATA_DIR) -> dict[str, str]:
    """Return {category_name: display_name} from each category JSON's display_name field."""
    names: dict[str, str] = {}
    cat_dir = data_dir / "categories"
    for path in sorted(cat_dir.glob("*.json")):
        raw = json.loads(path.read_text(encoding="utf-8"))
        names[raw["category"]] = raw["display_name"]
    return names
```

- [ ] Run: `uv run --frozen --offline pytest tests/test_data.py -v`
- [ ] Confirm: all PASS
- [ ] Run: `mise run check`
- [ ] Confirm: all PASS

- [ ] Commit:
```bash
git add src/shop_in_dutch/data.py src/shop_in_dutch/data/ tests/test_data.py
git commit -m "feat: add data layer with vocabulary JSON files and price formatting"
```
