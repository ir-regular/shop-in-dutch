# Task 05: Levels 3–5 (No-Hints, Cents)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Extend the game to support levels 3–5 — no-hint price lists (English names, revealed in Dutch after translation phase), and cent-based pricing (level 4: multiples of €0.10; level 5: any cent value).

**Architecture:** Level 3 is already wired into `LEVEL_CONFIGS` with `hints=False`. What's missing is: (1) cent price generation in `generate_round`, (2) a `cents_step` field in `LevelConfig`, (3) the Dutch reveal after the translation phase (already partially handled by `reveal_dutch=True` in `draw_price_list`). The game loop in `__main__.py` needs to trigger the reveal at the right moment.

**Prerequisites:** Tasks 01–04 complete and the game plays through levels 1–2.

---

## Files

- Modify: `src/shop_in_dutch/config.py` (add `cents_step` to `LevelConfig`)
- Modify: `src/shop_in_dutch/game.py` (`_pick_price` uses `cents_step`)
- Modify: `tests/test_config.py` (update for new field)
- Modify: `tests/test_game.py` (add cent pricing tests)
- Modify: `src/shop_in_dutch/__main__.py` (trigger Dutch reveal after translation phase)

---

## Step 1: Add `cents_step` to `LevelConfig`

`cents_step` is the granularity of cent values: `0` = whole euros only, `10` = multiples of 10 cents, `1` = any cent.

- [ ] Modify `src/shop_in_dutch/config.py` — add `cents_step: int` to `LevelConfig` and update all instances:

```python
@dataclass
class LevelConfig:
    items: int
    hints: bool
    min_price: Price
    max_price: Price
    max_total: Price
    use_quantities: bool
    use_units: bool
    cents_step: int  # 0 = whole euros, 10 = 10-cent steps, 1 = any cent


LEVEL_CONFIGS: dict[int, LevelConfig] = {
    1: LevelConfig(
        items=2,
        hints=True,
        min_price=Price(1, 0),
        max_price=Price(5, 0),
        max_total=Price(5, 0),
        use_quantities=False,
        use_units=False,
        cents_step=0,
    ),
    2: LevelConfig(
        items=3,
        hints=True,
        min_price=Price(1, 0),
        max_price=Price(10, 0),
        max_total=Price(20, 0),
        use_quantities=False,
        use_units=False,
        cents_step=0,
    ),
    3: LevelConfig(
        items=3,
        hints=False,
        min_price=Price(1, 0),
        max_price=Price(10, 0),
        max_total=Price(20, 0),
        use_quantities=False,
        use_units=False,
        cents_step=0,
    ),
    4: LevelConfig(
        items=4,
        hints=False,
        min_price=Price(1, 0),
        max_price=Price(10, 0),
        max_total=Price(20, 0),
        use_quantities=True,
        use_units=False,
        cents_step=10,
    ),
    5: LevelConfig(
        items=5,
        hints=False,
        min_price=Price(1, 0),
        max_price=Price(10, 0),
        max_total=Price(50, 0),
        use_quantities=True,
        use_units=True,
        cents_step=1,
    ),
}
```

- [ ] Add test to `tests/test_config.py`:

```python
def test_levels_1_to_3_have_whole_euros() -> None:
    for level in (1, 2, 3):
        assert LEVEL_CONFIGS[level].cents_step == 0


def test_level_4_has_10_cent_steps() -> None:
    assert LEVEL_CONFIGS[4].cents_step == 10


def test_level_5_has_any_cents() -> None:
    assert LEVEL_CONFIGS[5].cents_step == 1
```

- [ ] Run: `uv run --frozen --offline pytest tests/test_config.py -v`
- [ ] Confirm: all PASS
- [ ] Run: `mise run check`
- [ ] Confirm: all PASS

- [ ] Commit:
```bash
git add src/shop_in_dutch/config.py tests/test_config.py
git commit -m "feat: add cents_step to LevelConfig for levels 4-5"
```

---

## Step 2: Update `_pick_price` in `game.py` to handle cents

- [ ] Add these tests to `tests/test_game.py`:

```python
def test_generate_round_level4_prices_have_10_cent_steps() -> None:
    rng = random.Random(7)
    level = LEVEL_CONFIGS[4]
    for _ in range(20):
        r = generate_round(FRUIT, level, NUMBERS, rng)
        for _, price in r.price_list:
            assert price.cents % 10 == 0, f"Expected 10-cent step, got {price}"


def test_generate_round_level5_prices_can_have_any_cents() -> None:
    rng = random.Random(7)
    level = LEVEL_CONFIGS[5]
    all_cents: set[int] = set()
    for _ in range(100):
        r = generate_round(FRUIT, level, NUMBERS, rng)
        for _, price in r.price_list:
            all_cents.add(price.cents)
    # With 100 rounds we expect some non-10-multiple cents
    non_tens = {c for c in all_cents if c % 10 != 0}
    assert non_tens, "Expected some non-10-multiple cent values at level 5"
```

- [ ] Run: `uv run --frozen --offline pytest tests/test_game.py::test_generate_round_level4_prices_have_10_cent_steps tests/test_game.py::test_generate_round_level5_prices_can_have_any_cents -v`
- [ ] Confirm: FAIL (current `_pick_price` always returns whole euros)

- [ ] Modify `_pick_price` in `src/shop_in_dutch/game.py`:

```python
def _pick_price(level: LevelConfig, rng: random.Random) -> Price:
    """Pick a random price within level bounds, respecting cents_step."""
    min_total_cents = level.min_price.euros * 100 + level.min_price.cents
    max_total_cents = level.max_price.euros * 100 + level.max_price.cents

    if level.cents_step == 0:
        # Whole euros only
        euros = rng.randint(level.min_price.euros, level.max_price.euros)
        return Price(euros, 0)
    elif level.cents_step == 10:
        steps = list(range(min_total_cents, max_total_cents + 1, 10))
        total_cents = rng.choice(steps)
    else:
        total_cents = rng.randint(min_total_cents, max_total_cents)

    return Price(total_cents // 100, total_cents % 100)
```

Also update `generate_round` to use `_pick_price` for shopping items (replacing the inline whole-euro logic):

```python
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

    return Round(
        shopping_list=shopping_list,
        price_list=price_list,
        translations_given={},
        correct={},
        total_price=total_price,
        phase=Phase.TRANSLATING,
    )
```

- [ ] Run: `uv run --frozen --offline pytest tests/test_game.py -v`
- [ ] Confirm: all PASS
- [ ] Run: `mise run check`
- [ ] Confirm: all PASS

- [ ] Commit:
```bash
git add src/shop_in_dutch/game.py tests/test_game.py
git commit -m "feat: support cent-based pricing for levels 4-5"
```

---

## Step 3: Smoke test levels 3–4

- [ ] Run: `mise run game`
- [ ] Select a category, play to level 3 (20 correct translations), advance
- [ ] Verify: price list shows English names at level 3, Dutch names revealed after translation phase
- [ ] Advance to level 4 and verify prices include cents in 10-cent steps
