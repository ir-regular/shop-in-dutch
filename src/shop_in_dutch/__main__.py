from __future__ import annotations

import curses
import random

from shop_in_dutch.config import LEVEL_CONFIGS, can_advance
from shop_in_dutch.data import load_categories, load_display_names, load_numbers
from shop_in_dutch.game import check_total, generate_round, record_answer
from shop_in_dutch.screen import CursesScreen, Screen
from shop_in_dutch.state import GameState, Phase, Price
from shop_in_dutch.ui import (
    draw_category_select,
    draw_header,
    draw_input,
    draw_price_list,
    draw_progress_and_advance,
    draw_running_total,
    draw_shopping_list,
)


def _read_string(stdscr: curses.window, prompt_row: int, prompt: str) -> str:
    """Read a string from the user, showing typed characters on screen."""
    buf = ""
    while True:
        stdscr.clear()
        # Caller is responsible for redrawing the game state before calling this.
        # We just show the input line.
        stdscr.addstr(prompt_row, 2, f"{prompt}: {buf}_")
        stdscr.refresh()
        key = stdscr.getch()
        if key in (curses.KEY_ENTER, 10, 13):
            return buf
        elif key in (curses.KEY_BACKSPACE, 127, 8):
            buf = buf[:-1]
        elif 32 <= key <= 126:
            buf += chr(key)


def _category_select(
    stdscr: curses.window,
    categories: list[str],
    display_names: dict[str, str],
) -> list[str]:
    """Show category selection screen. Returns list of selected category names."""
    selected: set[str] = {categories[0]}
    cursor = 0
    screen = CursesScreen(stdscr)

    while True:
        screen.clear()
        draw_category_select(screen, categories, display_names, selected, cursor)
        screen.refresh()

        key = stdscr.getch()
        if key == curses.KEY_UP:
            cursor = max(0, cursor - 1)
        elif key == curses.KEY_DOWN:
            cursor = min(len(categories) - 1, cursor + 1)
        elif key == ord(" "):
            cat = categories[cursor]
            if cat in selected and len(selected) > 1:
                selected.remove(cat)
            elif cat not in selected:
                selected.add(cat)
        elif key in (curses.KEY_ENTER, 10, 13):
            if selected:
                return [c for c in categories if c in selected]


def _draw_game(
    stdscr: curses.window,
    screen: CursesScreen,
    state: GameState,
    current_idx: int,
    input_prompt: str,
    input_buf: str,
    reveal_dutch: bool,
) -> None:
    screen.clear()
    level_config = LEVEL_CONFIGS[state.level]
    assert state.current_round is not None
    draw_header(screen, state)
    draw_shopping_list(screen, state.current_round, current_idx)
    draw_price_list(screen, state.current_round, level_config, reveal_dutch)

    running_total = Price(0, 0)
    for item in state.current_round.shopping_list:
        if state.current_round.correct.get(item.english):
            price_map = dict(state.current_round.price_list)
            running_total = running_total + price_map[item]
    draw_running_total(screen, running_total)
    draw_input(screen, input_prompt, input_buf)
    draw_progress_and_advance(screen, state)
    screen.refresh()


def run_game(stdscr: curses.window) -> None:
    curses.curs_set(0)
    curses.start_color()
    curses.init_pair(1, curses.COLOR_GREEN, curses.COLOR_BLACK)
    curses.init_pair(2, curses.COLOR_RED, curses.COLOR_BLACK)
    curses.init_pair(3, curses.COLOR_YELLOW, curses.COLOR_BLACK)

    numbers = load_numbers()
    all_categories = load_categories()
    category_names = sorted(all_categories.keys())
    display_names = load_display_names()
    selected_names = _category_select(stdscr, category_names, display_names)
    word_pool = [item for name in selected_names for item in all_categories[name]]

    state = GameState()
    screen = CursesScreen(stdscr)
    rng = random.Random()

    while True:
        level_config = LEVEL_CONFIGS[state.level]
        state.current_round = generate_round(word_pool, level_config, numbers, rng)
        state.advance_available = False
        round_ = state.current_round

        # Translation phase
        for idx, item in enumerate(round_.shopping_list):
            while True:
                _draw_game(
                    stdscr, screen, state, idx, f"Translate item {idx + 1}", "", False
                )
                buf = ""
                # Input loop
                while True:
                    _draw_game(
                        stdscr,
                        screen,
                        state,
                        idx,
                        f"Translate item {idx + 1}",
                        buf,
                        False,
                    )
                    key = stdscr.getch()
                    if key in (curses.KEY_ENTER, 10, 13):
                        break
                    elif key in (curses.KEY_BACKSPACE, 127, 8):
                        buf = buf[:-1]
                    elif 32 <= key <= 126:
                        buf += chr(key)

                correct = record_answer(state, item, buf)
                round_.translations_given[item.english] = buf
                round_.correct[item.english] = correct

                # Show feedback and wait for keypress to continue
                if correct:
                    feedback = "Correct! Press any key to continue"
                else:
                    feedback = (
                        f'Wrong — it\'s "{item.dutch}". Press any key to continue'
                    )
                _draw_game(stdscr, screen, state, idx, feedback, "", False)
                stdscr.getch()
                break

        round_.phase = Phase.TOTAL

        # Total price phase
        while True:
            _draw_game(
                stdscr,
                screen,
                state,
                len(round_.shopping_list),
                "Total price in Dutch",
                "",
                False,
            )
            buf = ""
            while True:
                _draw_game(
                    stdscr,
                    screen,
                    state,
                    len(round_.shopping_list),
                    "Total price in Dutch",
                    buf,
                    False,
                )
                key = stdscr.getch()
                if key in (curses.KEY_ENTER, 10, 13):
                    break
                elif key in (curses.KEY_BACKSPACE, 127, 8):
                    buf = buf[:-1]
                elif 32 <= key <= 126:
                    buf += chr(key)

            total_correct = check_total(buf, round_.total_price, numbers)
            _draw_game(
                stdscr,
                screen,
                state,
                len(round_.shopping_list),
                "Total price in Dutch",
                buf,
                True,
            )
            stdscr.getch()
            break

        round_.phase = Phase.FEEDBACK

        # Check advancement
        if can_advance(state):
            state.advance_available = True

        # Wait for next round or level advance
        while True:
            _draw_game(
                stdscr, screen, state, -1, "Press Enter for next round", "", True
            )
            key = stdscr.getch()
            if key == ord(".") and state.advance_available:
                state.level += 1
                state.correct_at_level = 0
                state.words_seen_at_level = set()
                state.advance_available = False
                break
            elif key in (curses.KEY_ENTER, 10, 13):
                break


def main() -> None:
    curses.wrapper(run_game)


if __name__ == "__main__":
    main()
