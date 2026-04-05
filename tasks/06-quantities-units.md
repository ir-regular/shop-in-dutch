# Task 06: Quantities and Unit Phrases

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement level 4 quantities ("2x milk" → player types "melk") and level 5 unit phrases ("2 bottles of milk" → player types "twee flessen melk").

**Architecture:** `generate_round` gains logic for selecting a quantity (2–4) when `use_quantities=True` and building the display string. When `use_units=True`, it additionally selects a unit word and builds the full English phrase and expected Dutch phrase. The expected Dutch answer changes from `item.dutch` to `f"{number_word} {unit_dutch_plural} {item.dutch}"`. `record_answer` must use the round's stored expected answer, not just `item.dutch`.

**Prerequisites:** Tasks 01–05 complete.

---

## Files

- Modify: `src/shop_in_dutch/state.py` (add `display_label` and `expected_dutch` to `Round`)
- Modify: `src/shop_in_dutch/game.py` (quantity/unit logic in `generate_round`, `record_answer` update)
- Modify: `tests/test_game.py` (add quantity/unit tests)
- Modify: `tests/test_ui.py` (update snapshot if shopping list labels change)

---

## Step 1: Add `display_label` and `expected_dutch` to `Round`

The shopping list needs to show "2x milk" or "2 bottles of milk" as the display label, and the expected Dutch answer varies ("melk" vs "twee flessen melk").

- [ ] Modify `src/shop_in_dutch/state.py` — add two fields to `Round`:

```python
@dataclass
class Round:
    shopping_list: list[GroceryItem]
    price_list: list[tuple[GroceryItem, Price]]
    translations_given: dict[str, str]
    correct: dict[str, bool]
    total_price: Price
    phase: Phase
    display_labels: dict[str, str]   # item.english → display string shown to player
    expected_dutch: dict[str, str]   # item.english → correct Dutch answer
```

- [ ] Update `tests/test_state.py` — add the new fields to the `test_round_defaults` test:

```python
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
        display_labels={"apple": "apple"},
        expected_dutch={"apple": "appel"},
    )
    assert r.phase == Phase.TRANSLATING
    assert r.display_labels["apple"] == "apple"
    assert r.expected_dutch["apple"] == "appel"
```

- [ ] Run: `uv run --frozen --offline pytest tests/test_state.py -v`
- [ ] Confirm: FAIL (Round missing new fields)
- [ ] (After implementing) Run again: all PASS

- [ ] Run: `mise run check`
- [ ] Confirm: all PASS

- [ ] Commit:
```bash
git add src/shop_in_dutch/state.py tests/test_state.py
git commit -m "feat: add display_labels and expected_dutch to Round"
```

---

## Step 2: Update `generate_round` and `record_answer`

- [ ] Add these tests to `tests/test_game.py`:

```python
def test_generate_round_level1_display_labels_are_item_names() -> None:
    rng = random.Random(42)
    r = generate_round(FRUIT, LEVEL_CONFIGS[1], NUMBERS, rng)
    for item in r.shopping_list:
        assert r.display_labels[item.english] == item.english


def test_generate_round_level1_expected_dutch_is_item_dutch() -> None:
    rng = random.Random(42)
    r = generate_round(FRUIT, LEVEL_CONFIGS[1], NUMBERS, rng)
    for item in r.shopping_list:
        assert r.expected_dutch[item.english] == item.dutch


def test_generate_round_level4_display_labels_have_quantity_prefix() -> None:
    rng = random.Random(42)
    r = generate_round(FRUIT, LEVEL_CONFIGS[4], NUMBERS, rng)
    for item in r.shopping_list:
        label = r.display_labels[item.english]
        assert label.startswith(("2x", "3x", "4x")), f"Expected quantity prefix, got: {label}"


def test_generate_round_level4_expected_dutch_is_plain_word() -> None:
    """At level 4, quantities are shown but player only types the Dutch word (no number)."""
    rng = random.Random(42)
    r = generate_round(FRUIT, LEVEL_CONFIGS[4], NUMBERS, rng)
    for item in r.shopping_list:
        assert r.expected_dutch[item.english] == item.dutch


# Level 5 unit tests require items that have unit words defined.
MILK = GroceryItem(
    english="milk",
    english_plural="milk",
    dutch="melk",
    dutch_plural="melk",
    unit_english="bottle",
    unit_english_plural="bottles",
    unit_dutch="fles",
    unit_dutch_plural="flessen",
)
UNIT_POOL = [MILK] + [
    GroceryItem(
        english=f"item{i}",
        english_plural=f"items{i}",
        dutch=f"woord{i}",
        dutch_plural=f"woorden{i}",
        unit_english="box",
        unit_english_plural="boxes",
        unit_dutch="doos",
        unit_dutch_plural="dozen",
    )
    for i in range(14)
]

FULL_NUMBERS: dict[int, str] = {
    0: "nul", 1: "één", 2: "twee", 3: "drie", 4: "vier",
    **{i: str(i) for i in range(5, 101)},
}


def test_generate_round_level5_display_label_is_full_phrase() -> None:
    """Level 5: '2 bottles of milk'."""
    rng = random.Random(42)
    r = generate_round(UNIT_POOL, LEVEL_CONFIGS[5], FULL_NUMBERS, rng)
    for item in r.shopping_list:
        label = r.display_labels[item.english]
        # Should be "N <unit_plural> of <item_english_plural>" or similar
        assert " of " in label or item.unit_english is None


def test_generate_round_level5_expected_dutch_is_full_phrase() -> None:
    """Level 5: player types 'twee flessen melk'."""
    rng = random.Random(42)
    r = generate_round(UNIT_POOL, LEVEL_CONFIGS[5], FULL_NUMBERS, rng)
    milk_round_item = next(
        (item for item in r.shopping_list if item.english == "milk"), None
    )
    if milk_round_item is not None:
        expected = r.expected_dutch["milk"]
        # Should be "twee flessen melk" or "drie flessen melk" etc.
        assert "flessen" in expected
        assert "melk" in expected
```

- [ ] Run: `uv run --frozen --offline pytest tests/test_game.py::test_generate_round_level1_display_labels_are_item_names tests/test_game.py::test_generate_round_level4_display_labels_have_quantity_prefix -v`
- [ ] Confirm: FAIL

- [ ] Modify `src/shop_in_dutch/game.py` — update `generate_round` to build `display_labels` and `expected_dutch`, and update `record_answer` to use `expected_dutch` from the round:

```python
def _build_labels(
    shopping_list: list[GroceryItem],
    level: LevelConfig,
    numbers: dict[int, str],
    rng: random.Random,
) -> tuple[dict[str, str], dict[str, str]]:
    """Build display labels and expected Dutch answers for the shopping list."""
    display_labels: dict[str, str] = {}
    expected_dutch: dict[str, str] = {}

    for item in shopping_list:
        if not level.use_quantities:
            display_labels[item.english] = item.english
            expected_dutch[item.english] = item.dutch
        elif not level.use_units or item.unit_dutch is None:
            qty = rng.randint(2, 4)
            display_labels[item.english] = f"{qty}x {item.english}"
            expected_dutch[item.english] = item.dutch
        else:
            qty = rng.randint(2, 4)
            unit_en = item.unit_english_plural or item.unit_english or ""
            unit_nl = item.unit_dutch_plural or item.unit_dutch or ""
            number_word = numbers[qty]
            display_labels[item.english] = f"{qty} {unit_en} of {item.english_plural}"
            expected_dutch[item.english] = f"{number_word} {unit_nl} {item.dutch}"

    return display_labels, expected_dutch


def generate_round(
    word_pool: list[GroceryItem],
    level: LevelConfig,
    numbers: dict[int, str],
    rng: random.Random,
) -> Round:
    pool = list(word_pool)
    rng.shuffle(pool)
    shopping_list = pool[: level.items]

    shopping_prices: dict[GroceryItem, Price] = {}
    running_total = Price(0, 0)
    for item in shopping_list:
        remaining_cents = (
            level.max_total.euros * 100 + level.max_total.cents
            - running_total.euros * 100
            - running_total.cents
        )
        effective_max_cents = min(
            level.max_price.euros * 100 + level.max_price.cents,
            remaining_cents,
        )
        effective_max_cents = max(
            effective_max_cents,
            level.min_price.euros * 100 + level.min_price.cents,
        )
        effective_max = Price(effective_max_cents // 100, effective_max_cents % 100)
        capped_level = LevelConfig(
            items=level.items,
            hints=level.hints,
            min_price=level.min_price,
            max_price=effective_max,
            max_total=level.max_total,
            use_quantities=level.use_quantities,
            use_units=level.use_units,
            cents_step=level.cents_step,
        )
        price = _pick_price(capped_level, rng)
        shopping_prices[item] = price
        running_total = running_total + price

    total_price = running_total

    extra_pool = [item for item in pool if item not in shopping_prices]
    extra_count = max(0, PRICE_LIST_SIZE - len(shopping_list))
    extra_items = extra_pool[:extra_count]

    price_list: list[tuple[GroceryItem, Price]] = []
    for item in shopping_list:
        price_list.append((item, shopping_prices[item]))
    for item in extra_items:
        price_list.append((item, _pick_price(level, rng)))
    rng.shuffle(price_list)

    display_labels, expected_dutch = _build_labels(shopping_list, level, numbers, rng)

    return Round(
        shopping_list=shopping_list,
        price_list=price_list,
        translations_given={},
        correct={},
        total_price=total_price,
        phase=Phase.TRANSLATING,
        display_labels=display_labels,
        expected_dutch=expected_dutch,
    )


def record_answer(state: GameState, item: GroceryItem, given: str) -> bool:
    """Check the answer against the round's expected Dutch, update GameState."""
    assert state.current_round is not None
    expected = state.current_round.expected_dutch[item.english]
    correct = check_answer(given, expected)
    state.total_attempts += 1
    if correct:
        state.correct_at_level += 1
        state.total_correct += 1
        state.words_seen_at_level.add(item.dutch)
    return correct
```

- [ ] Update `tests/test_game.py` — fix `test_record_answer_*` tests to attach a round to state:

```python
def test_record_answer_correct_updates_state() -> None:
    item = make_item("apple", "appel")
    state = GameState(level=1)
    state.current_round = Round(
        shopping_list=[item],
        price_list=[(item, Price(1, 0))],
        translations_given={},
        correct={},
        total_price=Price(1, 0),
        phase=Phase.TRANSLATING,
        display_labels={"apple": "apple"},
        expected_dutch={"apple": "appel"},
    )
    result = record_answer(state, item, "appel")
    assert result is True
    assert state.correct_at_level == 1
    assert state.total_correct == 1
    assert state.total_attempts == 1


def test_record_answer_incorrect_updates_state() -> None:
    item = make_item("apple", "appel")
    state = GameState(level=1)
    state.current_round = Round(
        shopping_list=[item],
        price_list=[(item, Price(1, 0))],
        translations_given={},
        correct={},
        total_price=Price(1, 0),
        phase=Phase.TRANSLATING,
        display_labels={"apple": "apple"},
        expected_dutch={"apple": "appel"},
    )
    result = record_answer(state, item, "peer")
    assert result is False
    assert state.correct_at_level == 0
    assert state.total_attempts == 1


def test_record_answer_adds_to_words_seen() -> None:
    item = make_item("apple", "appel")
    state = GameState(level=1)
    state.current_round = Round(
        shopping_list=[item],
        price_list=[(item, Price(1, 0))],
        translations_given={},
        correct={},
        total_price=Price(1, 0),
        phase=Phase.TRANSLATING,
        display_labels={"apple": "apple"},
        expected_dutch={"apple": "appel"},
    )
    record_answer(state, item, "appel")
    assert "appel" in state.words_seen_at_level
```

- [ ] Run: `uv run --frozen --offline pytest tests/test_game.py -v`
- [ ] Confirm: all PASS
- [ ] Run: `mise run check`
- [ ] Confirm: all PASS

- [ ] Commit:
```bash
git add src/shop_in_dutch/game.py src/shop_in_dutch/state.py tests/test_game.py tests/test_state.py
git commit -m "feat: add quantity and unit phrase support for levels 4-5"
```

---

## Step 3: Update `ui.py` to use `display_labels`

The shopping list panel must show `display_labels[item.english]` instead of `item.english`.

- [ ] Modify `draw_shopping_list` in `src/shop_in_dutch/ui.py` — replace `item.english` with `round.display_labels.get(item.english, item.english)`:

```python
def draw_shopping_list(
    screen: Screen,
    round: Round,
    current_idx: int,
) -> None:
    row = 1
    screen.addstr(row, _LEFT_COL, "┌─ Shopping List " + "─" * 12 + "┐")
    row += 1
    for i, item in enumerate(round.shopping_list):
        label = round.display_labels.get(item.english, item.english)
        if item.english in round.correct:
            if round.correct[item.english]:
                status = "[✓]"
            else:
                expected = round.expected_dutch[item.english]
                status = f"[✗ → {expected}]"
        elif i == current_idx:
            status = "[ ]"
        else:
            status = "   "
        line = f"│ {i + 1}. {label:<14} {status:<14}│"
        screen.addstr(row, _LEFT_COL, line[:_PANEL_WIDTH])
        row += 1
    max_items = 7
    for _ in range(max_items - len(round.shopping_list)):
        screen.addstr(row, _LEFT_COL, "│" + " " * (_PANEL_WIDTH - 2) + "│")
        row += 1
    screen.addstr(row, _LEFT_COL, "└" + "─" * (_PANEL_WIDTH - 2) + "┘")
```

- [ ] Update `tests/test_ui.py` — the `make_round` helper needs `display_labels` and `expected_dutch`:

```python
def make_round(
    shopping: list[GroceryItem] | None = None,
    correct: dict[str, bool] | None = None,
    translations_given: dict[str, str] | None = None,
) -> Round:
    items = shopping or [MILK, BREAD, CHEESE]
    return Round(
        shopping_list=items,
        price_list=PRICE_LIST,
        translations_given=translations_given or {},
        correct=correct or {},
        total_price=Price(6, 0),
        phase=Phase.TRANSLATING,
        display_labels={item.english: item.english for item in items},
        expected_dutch={item.english: item.dutch for item in items},
    )
```

- [ ] Update snapshots: `uv run --frozen --offline pytest tests/test_ui.py --snapshot-update -v`
- [ ] Confirm: PASS and snapshots updated
- [ ] Review updated snapshots to confirm they look correct

- [ ] Run: `mise run check`
- [ ] Confirm: all PASS

- [ ] Commit:
```bash
git add src/shop_in_dutch/ui.py tests/test_ui.py tests/__snapshots__/
git commit -m "feat: show display_labels in shopping list panel (supports quantities and units)"
```

---

## Step 4: Smoke test level 5

- [ ] Run: `mise run game`
- [ ] Play through to level 5 (or temporarily lower `TRANSLATIONS_NEEDED` values to speed this up)
- [ ] Verify:
  - Level 4: shopping list shows "2x milk", "3x bread" etc.; player types just "melk", "brood"
  - Level 5: shopping list shows "2 bottles of milk"; player types "twee flessen melk"
  - Diacritics-forgiving match: typing "twee flessen melk" without diacritics also works
