from __future__ import annotations

import json
import unicodedata
from pathlib import Path

from shop_in_dutch.state import GroceryItem, Price

DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"


def normalise(text: str) -> str:
    """Lowercase, strip whitespace, remove diacritics (NFD decomposition)."""
    text = text.strip().lower()
    text = unicodedata.normalize("NFD", text)
    return "".join(c for c in text if unicodedata.category(c) != "Mn")


def format_price_dutch(price: Price, numbers: dict[int, str]) -> str:
    """Format a Price as a Dutch words string.

    Examples:
        Price(3, 50) -> "drie euro vijftig"
        Price(0, 50) -> "vijftig cent"
        Price(10, 0) -> "tien euro"
    """
    if price.euros == 0:
        return f"{numbers[price.cents]} cent"
    if price.cents == 0:
        return f"{numbers[price.euros]} euro"
    return f"{numbers[price.euros]} euro {numbers[price.cents]}"


def load_numbers(data_dir: Path = DATA_DIR) -> dict[int, str]:
    """Load numbers.json, return {0: "nul", 1: "één", ...}."""
    path = data_dir / "numbers.json"
    raw: dict[str, str] = json.loads(path.read_text(encoding="utf-8"))
    return {int(k): v for k, v in raw.items()}


def load_categories(data_dir: Path = DATA_DIR) -> dict[str, list[GroceryItem]]:
    """Scan data/categories/*.json, return {category_name: [GroceryItem, ...]}."""
    categories: dict[str, list[GroceryItem]] = {}
    cat_dir = data_dir / "categories"
    for path in sorted(cat_dir.glob("*.json")):
        raw = json.loads(path.read_text(encoding="utf-8"))
        category_name: str = raw["category"]
        items = [
            GroceryItem(
                english=item["english"],
                english_plural=item["english_plural"],
                dutch=item["dutch"],
                dutch_plural=item["dutch_plural"],
                unit_english=item["unit_english"],
                unit_english_plural=item["unit_english_plural"],
                unit_dutch=item["unit_dutch"],
                unit_dutch_plural=item["unit_dutch_plural"],
            )
            for item in raw["items"]
        ]
        categories[category_name] = items
    return categories


def load_display_names(data_dir: Path = DATA_DIR) -> dict[str, str]:
    """Return {category_name: display_name} from each category JSON."""
    names: dict[str, str] = {}
    cat_dir = data_dir / "categories"
    for path in sorted(cat_dir.glob("*.json")):
        raw = json.loads(path.read_text(encoding="utf-8"))
        names[raw["category"]] = raw["display_name"]
    return names
