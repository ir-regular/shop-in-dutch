from __future__ import annotations

import random

from shop_in_dutch.config import PRICE_LIST_SIZE, LevelConfig
from shop_in_dutch.data import format_price_dutch, normalise
from shop_in_dutch.state import GameState, GroceryItem, Phase, Price, Round


def check_answer(given: str, expected: str) -> bool:
    """Case-insensitive, diacritics-forgiving exact match."""
    return normalise(given) == normalise(expected)


def check_total(given: str, total: Price, numbers: dict[int, str]) -> bool:
    """Check the player's Dutch price string against the computed total."""
    expected = format_price_dutch(total, numbers)
    return normalise(given) == normalise(expected)


def check_euros(given: str, euros: int, numbers: dict[int, str]) -> bool:
    """Check just the euro part (e.g. 'zes' for 6)."""
    return normalise(given) == normalise(numbers[euros])


def check_cents(given: str, cents: int, numbers: dict[int, str]) -> bool:
    """Check just the cents part (e.g. 'vijftig' for 50)."""
    return normalise(given) == normalise(numbers[cents])


def _rand_price(
    min_cents: int, max_cents: int, cents_step: int, rng: random.Random
) -> int:
    """Pick a random price in cents, snapped to cents_step."""
    if cents_step == 0:
        # Whole euros only
        lo = (min_cents + 99) // 100  # ceil to next euro
        hi = max_cents // 100  # floor to euro
        return rng.randint(lo, hi) * 100
    steps = list(range(min_cents, max_cents + 1, cents_step))
    return rng.choice(steps)


def _pick_price(level: LevelConfig, rng: random.Random) -> Price:
    """Pick a random price within level bounds, respecting cents_step."""
    min_c = level.min_price.euros * 100 + level.min_price.cents
    max_c = level.max_price.euros * 100 + level.max_price.cents
    pc = _rand_price(min_c, max_c, level.cents_step, rng)
    return Price(pc // 100, pc % 100)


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

    # Assign prices to shopping items, respecting max_total.
    # First give every item min_price, then randomly distribute the remaining budget.
    n = len(shopping_list)
    min_cents = level.min_price.euros * 100 + level.min_price.cents
    max_cents = level.max_price.euros * 100 + level.max_price.cents
    budget_cents = level.max_total.euros * 100 + level.max_total.cents

    prices_cents = [min_cents] * n
    for i in range(n):
        headroom = budget_cents - sum(prices_cents)
        cap = min(max_cents, prices_cents[i] + headroom)
        prices_cents[i] = _rand_price(min_cents, cap, level.cents_step, rng)

    shopping_prices: dict[GroceryItem, Price] = {}
    for item, pc in zip(shopping_list, prices_cents):
        shopping_prices[item] = Price(pc // 100, pc % 100)

    total_price = sum(shopping_prices.values(), start=Price(0, 0))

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
