# Task 02: Game Logic

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement all pure game logic — round generation, answer checking, scoring, and total checking. No curses, no I/O.

**Architecture:** All functions in `game.py` are pure (or take explicit `rng` for randomness). `generate_round` picks shopping list items and fills the price list up to `PRICE_LIST_SIZE`, assigns prices within level constraints, and returns a `Round`. Answer checking uses `normalise()` from `data.py`.

**Tech Stack:** Python 3.12, random, pytest

**Prerequisites:** Task 01 complete.

---

## Files

- Create: `src/shop_in_dutch/game.py`
- Create: `tests/test_game.py`

---

## Step 1: Write failing tests for `check_answer`

- [ ] Create `tests/test_game.py`:

```python
import random

import pytest

from shop_in_dutch.config import LEVEL_CONFIGS, PRICE_LIST_SIZE
from shop_in_dutch.game import check_answer, check_total, generate_round, record_answer
from shop_in_dutch.state import GameState, GroceryItem, Phase, Price


# --- Helpers ---

def make_item(english: str, dutch: str) -> GroceryItem:
    return GroceryItem(
        english=english,
        english_plural=english + "s",
        dutch=dutch,
        dutch_plural=dutch + "s",
        unit_english=None,
        unit_english_plural=None,
        unit_dutch=None,
        unit_dutch_plural=None,
    )


NUMBERS: dict[int, str] = {
    i: str(i) for i in range(101)
}
# Override a few for format_price_dutch tests
NUMBERS[0] = "nul"
NUMBERS[1] = "één"
NUMBERS[2] = "twee"
NUMBERS[3] = "drie"
NUMBERS[5] = "vijf"
NUMBERS[50] = "vijftig"


FRUIT = [make_item(f"item{i}", f"woord{i}") for i in range(15)]


# --- check_answer ---

def test_check_answer_exact_match() -> None:
    assert check_answer("appel", "appel") is True


def test_check_answer_case_insensitive() -> None:
    assert check_answer("Appel", "appel") is True


def test_check_answer_strips_whitespace() -> None:
    assert check_answer("  appel  ", "appel") is True


def test_check_answer_diacritics_forgiving() -> None:
    assert check_answer("een", "één") is True


def test_check_answer_wrong_answer() -> None:
    assert check_answer("peer", "appel") is False


def test_check_answer_empty_string() -> None:
    assert check_answer("", "appel") is False


# --- check_total ---

def test_check_total_correct() -> None:
    assert check_total("drie euro", Price(3, 0), NUMBERS) is True


def test_check_total_incorrect() -> None:
    assert check_total("twee euro", Price(3, 0), NUMBERS) is False


def test_check_total_case_insensitive() -> None:
    assert check_total("Drie Euro", Price(3, 0), NUMBERS) is True


def test_check_total_with_cents() -> None:
    assert check_total("drie euro vijftig", Price(3, 50), NUMBERS) is True


# --- generate_round ---

def test_generate_round_returns_correct_shopping_list_size() -> None:
    rng = random.Random(42)
    level = LEVEL_CONFIGS[1]
    r = generate_round(FRUIT, level, NUMBERS, rng)
    assert len(r.shopping_list) == level.items


def test_generate_round_price_list_capped_at_price_list_size() -> None:
    rng = random.Random(42)
    level = LEVEL_CONFIGS[1]
    r = generate_round(FRUIT, level, NUMBERS, rng)
    assert len(r.price_list) <= PRICE_LIST_SIZE


def test_generate_round_shopping_items_in_price_list() -> None:
    rng = random.Random(42)
    level = LEVEL_CONFIGS[1]
    r = generate_round(FRUIT, level, NUMBERS, rng)
    price_list_items = {item for item, _ in r.price_list}
    for item in r.shopping_list:
        assert item in price_list_items


def test_generate_round_prices_within_bounds() -> None:
    rng = random.Random(42)
    level = LEVEL_CONFIGS[1]
    r = generate_round(FRUIT, level, NUMBERS, rng)
    for _, price in r.price_list:
        assert price >= level.min_price
        assert price <= level.max_price


def test_generate_round_total_within_max() -> None:
    rng = random.Random(42)
    level = LEVEL_CONFIGS[1]
    r = generate_round(FRUIT, level, NUMBERS, rng)
    assert r.total_price <= level.max_total


def test_generate_round_total_is_sum_of_shopping_list() -> None:
    rng = random.Random(42)
    level = LEVEL_CONFIGS[1]
    r = generate_round(FRUIT, level, NUMBERS, rng)
    price_map = dict(r.price_list)
    expected = sum(
        (price_map[item] for item in r.shopping_list), start=Price(0, 0)
    )
    assert r.total_price == expected


def test_generate_round_starts_in_translating_phase() -> None:
    rng = random.Random(42)
    r = generate_round(FRUIT, LEVEL_CONFIGS[1], NUMBERS, rng)
    assert r.phase == Phase.TRANSLATING


def test_generate_round_translations_given_empty() -> None:
    rng = random.Random(42)
    r = generate_round(FRUIT, LEVEL_CONFIGS[1], NUMBERS, rng)
    assert r.translations_given == {}
    assert r.correct == {}


def test_generate_round_deterministic_with_same_seed() -> None:
    level = LEVEL_CONFIGS[2]
    r1 = generate_round(FRUIT, level, NUMBERS, random.Random(99))
    r2 = generate_round(FRUIT, level, NUMBERS, random.Random(99))
    assert r1.shopping_list == r2.shopping_list
    assert r1.price_list == r2.price_list


def test_generate_round_small_pool_fills_what_it_can() -> None:
    small_pool = FRUIT[:3]
    rng = random.Random(42)
    r = generate_round(small_pool, LEVEL_CONFIGS[1], NUMBERS, rng)
    assert len(r.price_list) <= len(small_pool)


# --- record_answer ---

def test_record_answer_correct_updates_state() -> None:
    state = GameState(level=1)
    item = make_item("apple", "appel")
    result = record_answer(state, item, "appel")
    assert result is True
    assert state.correct_at_level == 1
    assert state.total_correct == 1
    assert state.total_attempts == 1


def test_record_answer_incorrect_updates_state() -> None:
    state = GameState(level=1)
    item = make_item("apple", "appel")
    result = record_answer(state, item, "peer")
    assert result is False
    assert state.correct_at_level == 0
    assert state.total_correct == 0
    assert state.total_attempts == 1


def test_record_answer_adds_to_words_seen() -> None:
    state = GameState(level=1)
    item = make_item("apple", "appel")
    record_answer(state, item, "appel")
    assert "appel" in state.words_seen_at_level
```

- [ ] Run: `uv run --frozen --offline pytest tests/test_game.py -v`
- [ ] Confirm: FAIL with `ModuleNotFoundError`

---

## Step 2: Implement `game.py`

- [ ] Create `src/shop_in_dutch/game.py`:

```python
from __future__ import annotations

import random

from shop_in_dutch.config import LEVEL_CONFIGS, PRICE_LIST_SIZE, LevelConfig
from shop_in_dutch.data import format_price_dutch, normalise
from shop_in_dutch.state import GameState, GroceryItem, Phase, Price, Round


def check_answer(given: str, expected: str) -> bool:
    """Case-insensitive, diacritics-forgiving exact match."""
    return normalise(given) == normalise(expected)


def check_total(given: str, total: Price, numbers: dict[int, str]) -> bool:
    """Check the player's Dutch price string against the computed total."""
    expected = format_price_dutch(total, numbers)
    return normalise(given) == normalise(expected)


def _pick_price(level: LevelConfig, rng: random.Random) -> Price:
    """Pick a random whole-euro price within level bounds."""
    min_euros = level.min_price.euros
    max_euros = level.max_price.euros
    return Price(rng.randint(min_euros, max_euros), 0)


def generate_round(
    word_pool: list[GroceryItem],
    level: LevelConfig,
    numbers: dict[int, str],
    rng: random.Random,
) -> Round:
    """Pick items, assign prices, build a Round.

    The shopping list has `level.items` items.
    The price list is filled up to PRICE_LIST_SIZE with shopping items first,
    then additional vocabulary items from the pool.
    Prices are retried if the running total would exceed max_total.
    """
    pool = list(word_pool)
    rng.shuffle(pool)

    shopping_list = pool[: level.items]

    # Assign prices to shopping items, respecting max_total
    shopping_prices: dict[GroceryItem, Price] = {}
    running_total = Price(0, 0)
    for item in shopping_list:
        remaining = Price(
            level.max_total.euros * 100 + level.max_total.cents
            - running_total.euros * 100
            - running_total.cents,
            0,
        )
        # Cap max price at what's left
        effective_max_euros = min(
            level.max_price.euros,
            remaining.euros,
        )
        effective_max_euros = max(effective_max_euros, level.min_price.euros)
        price = Price(rng.randint(level.min_price.euros, effective_max_euros), 0)
        shopping_prices[item] = price
        running_total = running_total + price

    total_price = running_total

    # Fill price list: shopping items first, then extras from pool
    extra_pool = [item for item in pool if item not in shopping_prices]
    extra_count = max(0, PRICE_LIST_SIZE - len(shopping_list))
    extra_items = extra_pool[:extra_count]

    # Assign arbitrary prices to extra items (not counted in total)
    price_list: list[tuple[GroceryItem, Price]] = []
    for item in shopping_list:
        price_list.append((item, shopping_prices[item]))
    for item in extra_items:
        price_list.append((item, _pick_price(level, rng)))

    rng.shuffle(price_list)

    return Round(
        shopping_list=shopping_list,
        price_list=price_list,
        translations_given={},
        correct={},
        total_price=total_price,
        phase=Phase.TRANSLATING,
    )


def record_answer(state: GameState, item: GroceryItem, given: str) -> bool:
    """Check the answer, update GameState, return whether it was correct."""
    correct = check_answer(given, item.dutch)
    state.total_attempts += 1
    if correct:
        state.correct_at_level += 1
        state.total_correct += 1
        state.words_seen_at_level.add(item.dutch)
    return correct
```

- [ ] Run: `uv run --frozen --offline pytest tests/test_game.py -v`
- [ ] Confirm: all PASS
- [ ] Run: `mise run check`
- [ ] Confirm: all PASS

- [ ] Commit:
```bash
git add src/shop_in_dutch/game.py tests/test_game.py
git commit -m "feat: add pure game logic (generate_round, check_answer, record_answer, check_total)"
```
