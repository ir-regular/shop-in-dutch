from syrupy.assertion import SnapshotAssertion

from shop_in_dutch.config import LEVEL_CONFIGS
from shop_in_dutch.screen import FakeScreen
from shop_in_dutch.state import GameState, GroceryItem, Phase, Price, Round
from shop_in_dutch.ui import (
    draw_category_select,
    draw_header,
    draw_input,
    draw_price_list,
    draw_progress_and_advance,
    draw_running_total,
    draw_shopping_list,
)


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


APPLE = make_item("apple", "appel")
BREAD = make_item("bread", "brood")
CHEESE = make_item("cheese", "kaas")
MILK = make_item("milk", "melk")
BUTTER = make_item("butter", "boter")
RICE = make_item("rice", "rijst")
EGG = make_item("egg", "ei")
WATER = GroceryItem(
    english="water",
    english_plural="water",
    dutch="water",
    dutch_plural="waters",
    unit_english="bottle",
    unit_english_plural="bottles",
    unit_dutch="fles",
    unit_dutch_plural="flessen",
)

PRICE_LIST = [
    (MILK, Price(2, 0)),
    (BREAD, Price(1, 0)),
    (CHEESE, Price(3, 0)),
    (APPLE, Price(1, 0)),
    (BUTTER, Price(2, 0)),
    (RICE, Price(1, 0)),
    (EGG, Price(1, 0)),
]


def make_round(
    shopping: list[GroceryItem] | None = None,
    correct: dict[str, bool] | None = None,
    translations_given: dict[str, str] | None = None,
) -> Round:
    return Round(
        shopping_list=shopping or [MILK, BREAD, CHEESE],
        price_list=PRICE_LIST,
        translations_given=translations_given or {},
        correct=correct or {},
        total_price=Price(6, 0),
        phase=Phase.TRANSLATING,
    )


def test_draw_header_no_advance(snapshot: SnapshotAssertion) -> None:
    screen = FakeScreen(24, 80)
    state = GameState(level=1, correct_at_level=4)
    draw_header(screen, state)
    assert screen.render() == snapshot


def test_draw_shopping_list_all_pending(snapshot: SnapshotAssertion) -> None:
    screen = FakeScreen(24, 80)
    draw_shopping_list(screen, make_round(), current_idx=0)
    assert screen.render() == snapshot


def test_draw_shopping_list_mixed_results(snapshot: SnapshotAssertion) -> None:
    screen = FakeScreen(24, 80)
    r = make_round(
        correct={"milk": True, "bread": False},
        translations_given={"milk": "melk", "bread": "bred"},
    )
    draw_shopping_list(screen, r, current_idx=2)
    assert screen.render() == snapshot


def test_draw_price_list_hints_on(snapshot: SnapshotAssertion) -> None:
    screen = FakeScreen(24, 80)
    draw_price_list(screen, make_round(), LEVEL_CONFIGS[1])
    assert screen.render() == snapshot


def test_draw_price_list_hints_off(snapshot: SnapshotAssertion) -> None:
    screen = FakeScreen(24, 80)
    draw_price_list(screen, make_round(), LEVEL_CONFIGS[3])
    assert screen.render() == snapshot


def test_draw_price_list_revealed(snapshot: SnapshotAssertion) -> None:
    screen = FakeScreen(24, 80)
    draw_price_list(screen, make_round(), LEVEL_CONFIGS[3], reveal_dutch=True)
    assert screen.render() == snapshot


def test_draw_running_total(snapshot: SnapshotAssertion) -> None:
    screen = FakeScreen(24, 80)
    draw_running_total(screen, Price(3, 50))
    assert screen.render() == snapshot


def test_draw_input(snapshot: SnapshotAssertion) -> None:
    screen = FakeScreen(24, 80)
    draw_input(screen, "Translate item 1", "mel")
    assert screen.render() == snapshot


def test_draw_advance_prompt(snapshot: SnapshotAssertion) -> None:
    screen = FakeScreen(24, 80)
    state = GameState(level=1, advance_available=True)
    draw_progress_and_advance(screen, state)
    assert screen.render() == snapshot


def test_draw_no_advance_prompt_when_unavailable(snapshot: SnapshotAssertion) -> None:
    screen = FakeScreen(24, 80)
    state = GameState(level=1, advance_available=False)
    draw_progress_and_advance(screen, state)
    assert screen.render() == snapshot


def test_draw_shopping_list_with_quantities(snapshot: SnapshotAssertion) -> None:
    screen = FakeScreen(24, 80)
    r = make_round(shopping=[APPLE, WATER, BREAD])
    r.quantities = {"apple": 3, "water": 1, "bread": 2}
    draw_shopping_list(screen, r, current_idx=0)
    assert screen.render() == snapshot


def test_draw_price_list_with_plurals(snapshot: SnapshotAssertion) -> None:
    screen = FakeScreen(24, 80)
    r = make_round(shopping=[APPLE, WATER, BREAD])
    r.quantities = {"apple": 3, "water": 1, "bread": 2}
    draw_price_list(screen, r, LEVEL_CONFIGS[4])
    assert screen.render() == snapshot


def test_draw_category_select(snapshot: SnapshotAssertion) -> None:
    screen = FakeScreen(24, 80)
    categories = ["fruit", "vegetables", "dairy"]
    display_names = {"fruit": "Fruit", "vegetables": "Vegetables", "dairy": "Dairy"}
    draw_category_select(
        screen, categories, display_names, selected={"fruit"}, cursor=0
    )
    assert screen.render() == snapshot
