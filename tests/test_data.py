from pathlib import Path

from shop_in_dutch.data import (
    format_price_dutch,
    load_categories,
    load_display_names,
    load_numbers,
    normalise,
)
from shop_in_dutch.state import Price

# Use the bundled data directory for integration-style tests
DATA_DIR = Path(__file__).parent.parent / "src" / "shop_in_dutch" / "data"


# --- normalise ---


def test_normalise_strips_whitespace() -> None:
    assert normalise("  appel  ") == "appel"


def test_normalise_lowercases() -> None:
    assert normalise("Appel") == "appel"


def test_normalise_strips_diacritics() -> None:
    assert normalise("appèl") == "appel"
    assert normalise("Héllo") == "hello"
    assert normalise("één") == "een"


def test_normalise_combined() -> None:
    assert normalise("  Drieëntwintig  ") == "drieentwintig"


# --- format_price_dutch ---

NUMBERS: dict[int, str] = {
    0: "nul",
    1: "één",
    2: "twee",
    3: "drie",
    10: "tien",
    15: "vijftien",
    50: "vijftig",
    75: "vijfenzeventig",
}


def test_format_whole_euros() -> None:
    assert format_price_dutch(Price(3, 0), NUMBERS) == "drie euro"


def test_format_euros_and_cents() -> None:
    assert format_price_dutch(Price(3, 50), NUMBERS) == "drie euro vijftig"


def test_format_cents_only() -> None:
    assert format_price_dutch(Price(0, 50), NUMBERS) == "vijftig cent"


def test_format_one_euro() -> None:
    assert format_price_dutch(Price(1, 0), NUMBERS) == "één euro"


def test_format_euros_and_nonzero_cents() -> None:
    assert format_price_dutch(Price(2, 75), NUMBERS) == "twee euro vijfenzeventig"


# --- load_numbers ---


def test_load_numbers_returns_int_keys() -> None:
    numbers = load_numbers(DATA_DIR)
    assert isinstance(next(iter(numbers)), int)


def test_load_numbers_has_zero_to_hundred() -> None:
    numbers = load_numbers(DATA_DIR)
    assert set(range(101)).issubset(numbers.keys())


def test_load_numbers_spot_checks() -> None:
    numbers = load_numbers(DATA_DIR)
    assert numbers[0] == "nul"
    assert numbers[1] == "één"
    assert numbers[10] == "tien"
    assert numbers[20] == "twintig"
    assert numbers[100] == "honderd"


# --- load_categories ---


def test_load_categories_returns_all_categories() -> None:
    cats = load_categories(DATA_DIR)
    assert "fruit" in cats
    assert "vegetables" in cats
    assert "dairy" in cats
    assert "meat_fish" in cats
    assert "bakery" in cats
    assert "cosmetics" in cats
    assert "household" in cats


def test_load_categories_items_have_required_fields() -> None:
    cats = load_categories(DATA_DIR)
    item = cats["fruit"][0]
    assert item.english
    assert item.english_plural
    assert item.dutch
    assert item.dutch_plural


def test_load_categories_each_has_enough_items() -> None:
    cats = load_categories(DATA_DIR)
    for name, items in cats.items():
        assert len(items) >= 10, f"{name} has only {len(items)} items"


def test_load_display_names_returns_correct_names() -> None:
    names = load_display_names(DATA_DIR)
    assert names["fruit"] == "Fruit"
    assert names["meat_fish"] == "Meat & Fish"
    assert names["household"] == "Household"
