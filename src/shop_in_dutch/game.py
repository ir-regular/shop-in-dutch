from __future__ import annotations

import random

from shop_in_dutch.config import PRICE_LIST_SIZE, LevelConfig
from shop_in_dutch.data import format_price_dutch, normalise
from shop_in_dutch.state import GameState, GroceryItem, Phase, Price, Round


def is_countable(item: GroceryItem) -> bool:
    """An item is countable if its plural form differs from singular."""
    return item.english != item.english_plural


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


def expected_dutch(
    item: GroceryItem,
    quantity: int,
    numbers: dict[int, str],
    use_units: bool = False,
) -> str:
    """Build the expected Dutch translation for an item with quantity.

    Without units:
        qty 1 countable: "één appel"
        qty 2+ countable: "twee appels"
        uncountable: "water"

    With units (when item has unit data):
        qty 1: "één fles water" / "één zak appels"
        qty 2+: "twee flessen water" / "twee zakken appels"
        Falls back to without-units behaviour if no unit data.
    """
    if use_units and item.unit_dutch is not None:
        if quantity == 1:
            unit = item.unit_dutch
        else:
            unit = item.unit_dutch_plural
        noun = item.dutch_plural if is_countable(item) else item.dutch
        return f"{numbers[quantity]} {unit} {noun}"
    if not is_countable(item):
        return item.dutch
    if quantity == 1:
        return f"{numbers[1]} {item.dutch}"
    return f"{numbers[quantity]} {item.dutch_plural}"


def display_english(item: GroceryItem, quantity: int, use_units: bool = False) -> str:
    """Build the English display string for a shopping list item.

    Without units:
        qty 1 countable: "1 apple"
        qty 2+ countable: "2 apples"
        uncountable: "water"

    With units (when item has unit data):
        qty 1: "1 bottle of water" / "1 bag of apples"
        qty 2+: "2 bottles of water" / "2 bags of apples"
        Falls back to without-units behaviour if no unit data.
    """
    if use_units and item.unit_english is not None:
        if quantity == 1:
            unit = item.unit_english
        else:
            unit = item.unit_english_plural
        noun = item.english_plural if is_countable(item) else item.english
        return f"{quantity} {unit} of {noun}"
    if not is_countable(item):
        return item.english
    if quantity == 1:
        return f"1 {item.english}"
    return f"{quantity} {item.english_plural}"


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

    # Assign quantities (level 4+: 1-10 for countable, 1 for uncountable)
    quantities: dict[str, int] = {}
    min_cents = level.min_price.euros * 100 + level.min_price.cents
    max_cents = level.max_price.euros * 100 + level.max_price.cents
    budget_cents = level.max_total.euros * 100 + level.max_total.cents
    if level.use_quantities:
        for item in shopping_list:
            if is_countable(item):
                # Cap quantity so min_price * total_qty stays within budget
                already = sum(quantities.values()) if quantities else 0
                remaining_slots = len(shopping_list) - len(quantities) - 1
                max_qty = (
                    budget_cents - (already + remaining_slots) * min_cents
                ) // min_cents
                max_qty = max(1, min(10, max_qty))
                quantities[item.english] = rng.randint(1, max_qty)
            else:
                quantities[item.english] = 1

    # Assign prices to shopping items, respecting max_total.
    # First give every item min_price, then randomly distribute the remaining budget.
    n = len(shopping_list)

    prices_cents = [min_cents] * n
    qtys = [quantities.get(item.english, 1) for item in shopping_list]
    for i in range(n):
        spent = sum(p * q for p, q in zip(prices_cents, qtys))
        headroom = (budget_cents - spent) // qtys[i] + prices_cents[i]
        cap = min(max_cents, headroom)
        prices_cents[i] = _rand_price(min_cents, cap, level.cents_step, rng)

    shopping_prices: dict[GroceryItem, Price] = {}
    for item, pc in zip(shopping_list, prices_cents):
        shopping_prices[item] = Price(pc // 100, pc % 100)

    total_cents = sum(p * q for p, q in zip(prices_cents, qtys))
    total_price = Price(total_cents // 100, total_cents % 100)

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
        quantities=quantities,
    )


def record_answer(
    state: GameState,
    item: GroceryItem,
    given: str,
    quantity: int = 1,
    numbers: dict[int, str] | None = None,
    use_units: bool = False,
) -> bool:
    """Check the answer, update GameState, return whether it was correct.

    When numbers is provided (levels with quantities), the expected answer
    includes the number word (e.g. "twee appels"). For uncountable items,
    expected_dutch returns the bare noun regardless of quantity.
    When use_units is True, unit phrases are expected (e.g. "twee flessen water").
    """
    if numbers is not None:
        expected = expected_dutch(item, quantity, numbers, use_units)
    else:
        expected = item.dutch
    correct = check_answer(given, expected)
    state.total_attempts += 1
    if correct:
        state.correct_at_level += 1
        state.total_correct += 1
        state.words_seen_at_level.add(item.dutch)
    return correct
