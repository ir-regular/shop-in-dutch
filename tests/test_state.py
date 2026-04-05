from shop_in_dutch.state import GameState, GroceryItem, Phase, Price, Round


def test_price_add_whole_euros() -> None:
    assert Price(1, 0) + Price(2, 0) == Price(3, 0)


def test_price_add_carries_cents() -> None:
    assert Price(1, 50) + Price(1, 75) == Price(3, 25)


def test_price_add_identity() -> None:
    assert Price(0, 0) + Price(3, 50) == Price(3, 50)


def test_price_sum_via_start() -> None:
    prices = [Price(1, 0), Price(2, 50), Price(0, 75)]
    assert sum(prices, start=Price(0, 0)) == Price(4, 25)


def test_price_ordering() -> None:
    assert Price(1, 0) < Price(2, 0)
    assert Price(1, 50) <= Price(1, 50)
    assert Price(3, 0) > Price(2, 99)
    assert Price(1, 0) >= Price(1, 0)


def test_price_frozen() -> None:
    p = Price(1, 0)
    try:
        p.euros = 2  # type: ignore[misc]
        assert False, "should have raised"
    except Exception:
        pass


def test_phase_members() -> None:
    assert Phase.TRANSLATING.value == "translating"
    assert Phase.TOTAL.value == "total"
    assert Phase.FEEDBACK.value == "feedback"


def test_grocery_item_frozen() -> None:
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
    try:
        item.english = "pear"  # type: ignore[misc]
        assert False, "should have raised"
    except Exception:
        pass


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
    )
    assert r.phase == Phase.TRANSLATING
    assert r.total_price == Price(1, 0)


def test_game_state_defaults() -> None:
    state = GameState()
    assert state.level == 1
    assert state.correct_at_level == 0
    assert state.advance_available is False
    assert state.current_round is None
