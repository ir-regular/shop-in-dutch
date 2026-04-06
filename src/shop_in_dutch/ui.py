from __future__ import annotations

from shop_in_dutch.config import PRICE_LIST_SIZE, TRANSLATIONS_NEEDED, LevelConfig
from shop_in_dutch.game import display_english, is_countable
from shop_in_dutch.screen import Screen
from shop_in_dutch.state import GameState, Price, Round

# Panel dimensions (fits in 80×24)
_LEFT_COL = 0
_RIGHT_COL = 42
_PANEL_WIDTH = 38
_INNER = _PANEL_WIDTH - 4  # usable chars between "│ " and " │"


def _format_euro(price: Price) -> str:
    return f"€{price.euros}.{price.cents:02d}"


def _box_top(title: str) -> str:
    fill = _PANEL_WIDTH - 5 - len(title)  # 5 = "┌─ " (3) + " " (1) + "┐" (1)
    return f"┌─ {title} " + "─" * fill + "┐"


def _box_row(content: str) -> str:
    return f"│ {content:<{_INNER}} │"


def _box_empty() -> str:
    return "│" + " " * (_PANEL_WIDTH - 2) + "│"


def _box_bottom() -> str:
    return "└" + "─" * (_PANEL_WIDTH - 2) + "┘"


def draw_header(screen: Screen, state: GameState) -> None:
    rows, cols = screen.getmaxyx()
    level_text = f" Level {state.level}"
    needed = TRANSLATIONS_NEEDED.get(state.level)
    if needed is not None:
        progress_text = f"{state.correct_at_level}/{needed} translations"
    else:
        progress_text = f"{state.correct_at_level} translations"
    screen.addstr(0, 0, level_text)
    screen.addstr(0, cols - len(progress_text) - 1, progress_text)


def draw_shopping_list(
    screen: Screen,
    round: Round,
    current_idx: int,
    use_units: bool = False,
) -> None:
    """Draw the left panel showing shopping list items and their status."""
    row = 2
    screen.addstr(row, _LEFT_COL, _box_top("Shopping List"))
    row += 1
    for i, item in enumerate(round.shopping_list):
        if item.english in round.correct:
            if round.correct[item.english]:
                status = "[✓]"
            else:
                status = "[✗]"
        elif i == current_idx:
            status = "[ ]"
        else:
            status = "   "
        if item.english in round.quantities:
            qty = round.quantities[item.english]
            name = display_english(item, qty, use_units)
        else:
            name = item.english
        content = f"{i + 1}. {name:<14} {status}"
        screen.addstr(row, _LEFT_COL, _box_row(content))
        row += 1
    # Pad remaining rows to match price list height
    for _ in range(PRICE_LIST_SIZE - len(round.shopping_list)):
        screen.addstr(row, _LEFT_COL, _box_empty())
        row += 1
    screen.addstr(row, _LEFT_COL, _box_bottom())


def draw_price_list(
    screen: Screen,
    round: Round,
    level: LevelConfig,
    reveal_dutch: bool = False,
    highlight_attr: int = 0,
) -> None:
    """Draw the right panel showing the price list.

    On hint levels (level.hints=True), item names shown in Dutch.
    On no-hint levels, shown in English unless reveal_dutch=True.
    When highlight_attr is set, shopping list items are drawn with that attr.
    """
    shopping_items = set(round.shopping_list)
    row = 2
    screen.addstr(row, _RIGHT_COL, _box_top("Prices"))
    row += 1
    show_dutch = level.hints or reveal_dutch
    use_plurals = level.use_quantities and show_dutch
    for item, price in round.price_list:
        if show_dutch:
            if use_plurals and is_countable(item):
                name = item.dutch_plural
            else:
                name = item.dutch
        else:
            name = item.english
        # Append unit hint for levels with units
        if level.use_units and item.unit_dutch is not None:
            if show_dutch:
                name = f"{name} ({item.unit_dutch})"
            else:
                name = f"{name} ({item.unit_english})"
        price_str = _format_euro(price)
        dots = "." * max(1, _INNER - len(name) - len(price_str) - 2)
        content = f"{name} {dots} {price_str}"
        attr = highlight_attr if highlight_attr and item in shopping_items else 0
        screen.addstr(row, _RIGHT_COL, _box_row(content), attr)
        row += 1
    # Pad remaining rows
    for _ in range(PRICE_LIST_SIZE - len(round.price_list)):
        screen.addstr(row, _RIGHT_COL, _box_empty())
        row += 1
    screen.addstr(row, _RIGHT_COL, _box_bottom())


# Running total: header(1) + gap(1) + border(1) + items + border(1) + gap(1)
_TOTAL_ROW = 1 + 1 + 1 + PRICE_LIST_SIZE + 1 + 1


def draw_running_total(screen: Screen, total: Price) -> None:
    text = f"Running total: {_format_euro(total)}"
    rows, cols = screen.getmaxyx()
    col = (cols - len(text)) // 2
    screen.addstr(_TOTAL_ROW, col, text)


def draw_input(
    screen: Screen, prompt: str, current_input: str, feedback: str = ""
) -> None:
    if feedback:
        screen.addstr(_TOTAL_ROW + 2, 2, feedback)
    screen.addstr(_TOTAL_ROW + 3, 2, f"{prompt}: {current_input}_")


def draw_progress_and_advance(screen: Screen, state: GameState) -> None:
    if state.advance_available:
        next_level = state.level + 1
        screen.addstr(_TOTAL_ROW + 5, 2, f"Press . to advance to level {next_level}")


def draw_category_select(
    screen: Screen,
    categories: list[str],
    display_names: dict[str, str],
    selected: set[str],
    cursor: int,
) -> None:
    """Draw the category selection screen."""
    screen.clear()
    screen.addstr(0, 2, "Shop in Dutch")
    screen.addstr(2, 2, "Select categories (space to toggle, enter to start):")
    for i, cat in enumerate(categories):
        marker = "x" if cat in selected else " "
        prefix = ">" if i == cursor else " "
        screen.addstr(4 + i, 2, f"{prefix} [{marker}] {display_names.get(cat, cat)}")
    screen.addstr(4 + len(categories) + 1, 2, "At least one category must be selected.")
