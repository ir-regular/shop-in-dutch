from shop_in_dutch.config import (
    LEVEL_CONFIGS,
    PRICE_LIST_SIZE,
    TRANSLATIONS_NEEDED,
    can_advance,
)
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
    state = GameState(level=6, correct_at_level=999)
    assert can_advance(state) is False


def test_translations_needed_has_all_levels() -> None:
    assert set(TRANSLATIONS_NEEDED.keys()) == {1, 2, 3, 4, 5, 6}
    assert TRANSLATIONS_NEEDED[6] is None


def test_level_configs_has_all_levels() -> None:
    assert set(LEVEL_CONFIGS.keys()) == {1, 2, 3, 4, 5, 6}


def test_level_1_has_hints() -> None:
    assert LEVEL_CONFIGS[1].hints is True


def test_level_2_has_hints() -> None:
    assert LEVEL_CONFIGS[2].hints is True


def test_level_3_no_hints() -> None:
    assert LEVEL_CONFIGS[3].hints is False


def test_level_4_has_hints() -> None:
    assert LEVEL_CONFIGS[4].hints is True


def test_level_5_has_hints() -> None:
    assert LEVEL_CONFIGS[5].hints is True


def test_level_6_no_hints() -> None:
    assert LEVEL_CONFIGS[6].hints is False


def test_price_list_size_is_positive() -> None:
    assert PRICE_LIST_SIZE > 0
