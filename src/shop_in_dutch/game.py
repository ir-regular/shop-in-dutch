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
            level.max_total.euros * 100
            + level.max_total.cents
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
