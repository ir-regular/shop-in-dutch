import random

from shop_in_dutch.config import LEVEL_CONFIGS, PRICE_LIST_SIZE, LevelConfig
from shop_in_dutch.game import (
    check_answer,
    check_cents,
    check_euros,
    check_total,
    generate_round,
    record_answer,
)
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


NUMBERS: dict[int, str] = {i: str(i) for i in range(101)}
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


# --- _rand_price via generate_round ---


def test_generate_round_whole_euros_only_when_cents_step_zero() -> None:
    level = LevelConfig(
        items=2,
        hints=True,
        min_price=Price(1, 0),
        max_price=Price(5, 0),
        max_total=Price(10, 0),
        use_quantities=False,
        use_units=False,
        cents_step=0,
    )
    for seed in range(50):
        r = generate_round(FRUIT, level, NUMBERS, random.Random(seed))
        for _, price in r.price_list:
            assert price.cents == 0, f"seed {seed}: got cents in {price}"


def test_generate_round_10_cent_steps_when_cents_step_10() -> None:
    level = LevelConfig(
        items=2,
        hints=True,
        min_price=Price(1, 0),
        max_price=Price(5, 0),
        max_total=Price(10, 0),
        use_quantities=False,
        use_units=False,
        cents_step=10,
    )
    for seed in range(50):
        r = generate_round(FRUIT, level, NUMBERS, random.Random(seed))
        for _, price in r.price_list:
            assert price.cents % 10 == 0, f"seed {seed}: {price} not 10-cent step"


def test_generate_round_any_cents_when_cents_step_1() -> None:
    level = LevelConfig(
        items=2,
        hints=True,
        min_price=Price(1, 0),
        max_price=Price(5, 0),
        max_total=Price(10, 0),
        use_quantities=False,
        use_units=False,
        cents_step=1,
    )
    all_cents: set[int] = set()
    for seed in range(200):
        r = generate_round(FRUIT, level, NUMBERS, random.Random(seed))
        for _, price in r.price_list:
            all_cents.add(price.cents)
    non_tens = {c for c in all_cents if c % 10 != 0}
    assert non_tens, "Expected some non-10-multiple cent values"


# --- check_euros ---


def test_check_euros_correct() -> None:
    assert check_euros("drie", 3, NUMBERS) is True


def test_check_euros_incorrect() -> None:
    assert check_euros("twee", 3, NUMBERS) is False


def test_check_euros_case_insensitive() -> None:
    assert check_euros("Drie", 3, NUMBERS) is True


# --- check_cents ---


def test_check_cents_correct() -> None:
    assert check_cents("vijftig", 50, NUMBERS) is True


def test_check_cents_incorrect() -> None:
    assert check_cents("drie", 50, NUMBERS) is False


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


def test_generate_round_total_within_max_many_seeds() -> None:
    for level_num in (1, 2, 3):
        level = LEVEL_CONFIGS[level_num]
        for seed in range(100):
            r = generate_round(FRUIT, level, NUMBERS, random.Random(seed))
            assert r.total_price <= level.max_total, (
                f"level {level_num} seed {seed}: "
                f"total {r.total_price} > max {level.max_total}"
            )


def test_generate_round_tight_budget_two_items_at_max_price() -> None:
    """max_total exactly equals items * max_price — every item must get max."""
    level = LevelConfig(
        items=2,
        hints=True,
        min_price=Price(10, 0),
        max_price=Price(10, 0),
        max_total=Price(20, 0),
        use_quantities=False,
        use_units=False,
    )
    for seed in range(50):
        r = generate_round(FRUIT, level, NUMBERS, random.Random(seed))
        assert r.total_price == Price(20, 0)


def test_generate_round_tight_budget_cannot_exceed() -> None:
    """max_total less than items * max_price — total must stay within budget."""
    level = LevelConfig(
        items=3,
        hints=True,
        min_price=Price(1, 0),
        max_price=Price(10, 0),
        max_total=Price(10, 0),
        use_quantities=False,
        use_units=False,
    )
    for seed in range(100):
        r = generate_round(FRUIT, level, NUMBERS, random.Random(seed))
        assert r.total_price <= Price(10, 0), (
            f"seed {seed}: total {r.total_price} > max Price(10, 0)"
        )


def test_generate_round_min_equals_max_price() -> None:
    """When min_price == max_price, every item gets that exact price."""
    level = LevelConfig(
        items=3,
        hints=True,
        min_price=Price(5, 0),
        max_price=Price(5, 0),
        max_total=Price(15, 0),
        use_quantities=False,
        use_units=False,
    )
    r = generate_round(FRUIT, level, NUMBERS, random.Random(42))
    assert r.total_price == Price(15, 0)
    price_map = dict(r.price_list)
    for item in r.shopping_list:
        assert price_map[item] == Price(5, 0)


def test_generate_round_budget_forces_min_on_later_items() -> None:
    """If early items use most of the budget, later items get min_price."""
    level = LevelConfig(
        items=2,
        hints=True,
        min_price=Price(1, 0),
        max_price=Price(9, 0),
        max_total=Price(10, 0),
        use_quantities=False,
        use_units=False,
    )
    for seed in range(100):
        r = generate_round(FRUIT, level, NUMBERS, random.Random(seed))
        assert r.total_price <= Price(10, 0), (
            f"seed {seed}: total {r.total_price} > max Price(10, 0)"
        )
        # Each price must be within bounds
        price_map = dict(r.price_list)
        for item in r.shopping_list:
            assert price_map[item] >= Price(1, 0)
            assert price_map[item] <= Price(9, 0)


def test_generate_round_total_is_sum_of_shopping_list() -> None:
    rng = random.Random(42)
    level = LEVEL_CONFIGS[1]
    r = generate_round(FRUIT, level, NUMBERS, rng)
    price_map = dict(r.price_list)
    expected = sum((price_map[item] for item in r.shopping_list), start=Price(0, 0))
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
