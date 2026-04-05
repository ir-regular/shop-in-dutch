from __future__ import annotations

from shop_in_dutch.config import LevelConfig
from shop_in_dutch.screen import Screen
from shop_in_dutch.state import GameState, Phase, Price, Round

# Panel dimensions (fits in 80×24)
_LEFT_COL = 0
_RIGHT_COL = 42
_PANEL_WIDTH = 38
_PANEL_INNER = 36  # inner content width


def _format_euro(price: Price) -> str:
    return f"€{price.euros}.{price.cents:02d}"


def draw_header(screen: Screen, state: GameState) -> None:
    rows, cols = screen.getmaxyx()
    level_text = f" Level {state.level}"
    needed = 20  # default, shown even when not advancing
    progress_text = f"{state.correct_at_level}/{needed} translations"
    screen.addstr(0, 0, level_text)
    screen.addstr(0, cols - len(progress_text) - 1, progress_text)


def draw_shopping_list(
    screen: Screen,
    round: Round,
    current_idx: int,
) -> None:
    """Draw the left panel showing shopping list items and their status."""
    row = 1
    screen.addstr(row, _LEFT_COL, "┌─ Shopping List " + "─" * 12 + "┐")
    row += 1
    for i, item in enumerate(round.shopping_list):
        if item.english in round.correct:
            if round.correct[item.english]:
                status = "[✓]"
            else:
                expected = item.dutch
                status = f"[✗ → {expected}]"
        elif i == current_idx:
            status = "[ ]"
        else:
            status = "   "
        line = f"│ {i + 1}. {item.english:<14} {status:<14}│"
        screen.addstr(row, _LEFT_COL, line[:_PANEL_WIDTH])
        row += 1
    # Pad remaining rows
    max_items = 7
    for _ in range(max_items - len(round.shopping_list)):
        screen.addstr(row, _LEFT_COL, "│" + " " * (_PANEL_WIDTH - 2) + "│")
        row += 1
    screen.addstr(row, _LEFT_COL, "└" + "─" * (_PANEL_WIDTH - 2) + "┘")


def draw_price_list(
    screen: Screen,
    round: Round,
    level: LevelConfig,
    reveal_dutch: bool = False,
) -> None:
    """Draw the right panel showing the price list.

    On hint levels (level.hints=True), item names shown in Dutch.
    On no-hint levels, shown in English unless reveal_dutch=True.
    """
    row = 1
    screen.addstr(row, _RIGHT_COL, "┌─ Prices " + "─" * 18 + "┐")
    row += 1
    for item, price in round.price_list:
        if level.hints or reveal_dutch:
            name = item.dutch
        else:
            name = item.english
        price_str = _format_euro(price)
        dots = "." * max(1, _PANEL_INNER - len(name) - len(price_str) - 1)
        line = f"│ {name} {dots} {price_str} │"
        screen.addstr(row, _RIGHT_COL, line[:_PANEL_WIDTH])
        row += 1
    # Pad remaining rows
    max_rows = 7
    for _ in range(max_rows - len(round.price_list)):
        screen.addstr(row, _RIGHT_COL, "│" + " " * (_PANEL_WIDTH - 2) + "│")
        row += 1
    screen.addstr(row, _RIGHT_COL, "└" + "─" * (_PANEL_WIDTH - 2) + "┘")


def draw_running_total(screen: Screen, total: Price) -> None:
    text = f"Running total: {_format_euro(total)}"
    rows, cols = screen.getmaxyx()
    col = (cols - len(text)) // 2
    screen.addstr(10, col, text)


def draw_input(screen: Screen, prompt: str, current_input: str) -> None:
    screen.addstr(12, 2, f"{prompt}: {current_input}_")


def draw_progress_and_advance(screen: Screen, state: GameState) -> None:
    if state.advance_available:
        next_level = state.level + 1
        screen.addstr(14, 2, f"Press . to advance to level {next_level}")


def draw_category_select(
    screen: Screen,
    categories: list[str],
    display_names: dict[str, str],
    selected: set[str],
    cursor: int,
) -> None:
    """Draw the category selection screen."""
    screen.clear()
    screen.addstr(0, 2, "Dutch Shopping Game")
    screen.addstr(2, 2, "Select categories (space to toggle, enter to start):")
    for i, cat in enumerate(categories):
        marker = "x" if cat in selected else " "
        prefix = ">" if i == cursor else " "
        screen.addstr(4 + i, 2, f"{prefix} [{marker}] {display_names.get(cat, cat)}")
    screen.addstr(4 + len(categories) + 1, 2, "At least one category must be selected.")
