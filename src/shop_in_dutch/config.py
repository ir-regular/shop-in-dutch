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
    cents_step: int = 0  # 0 = whole euros, 10 = 10-cent steps, 1 = any cent


LEVEL_CONFIGS: dict[int, LevelConfig] = {
    1: LevelConfig(
        items=2,
        hints=True,
        min_price=Price(1, 0),
        max_price=Price(5, 0),
        max_total=Price(10, 0),
        use_quantities=False,
        use_units=False,
    ),
    2: LevelConfig(
        items=2,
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
        hints=True,
        min_price=Price(1, 0),
        max_price=Price(10, 0),
        max_total=Price(20, 0),
        use_quantities=True,
        use_units=False,
        cents_step=10,
    ),
    5: LevelConfig(
        items=5,
        hints=True,
        min_price=Price(1, 0),
        max_price=Price(10, 0),
        max_total=Price(50, 0),
        use_quantities=True,
        use_units=True,
        cents_step=10,
    ),
    6: LevelConfig(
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

TRANSLATIONS_NEEDED: dict[int, int | None] = {
    1: 20,
    2: 20,
    3: 20,
    4: 20,
    5: 20,
    6: None,
}


def can_advance(state: GameState) -> bool:
    needed = TRANSLATIONS_NEEDED.get(state.level)
    return needed is not None and state.correct_at_level >= needed
