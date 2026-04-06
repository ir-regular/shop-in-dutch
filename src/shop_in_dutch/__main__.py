from __future__ import annotations

import curses
import random
import sys

from shop_in_dutch.config import LEVEL_CONFIGS, TRANSLATIONS_NEEDED, can_advance
from shop_in_dutch.data import (
    load_categories,
    load_display_names,
    load_numbers,
)
from shop_in_dutch.game import (
    check_cents,
    check_euros,
    display_english,
    expected_dutch,
    generate_round,
    record_answer,
)
from shop_in_dutch.screen import CursesScreen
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


class _Quit(Exception):
    pass


def _getch(stdscr: curses.window) -> int:
    """Read a key, raising _Quit on ESC."""
    key = stdscr.getch()
    if key == 27:  # ESC
        raise _Quit
    return key


def _read_string(stdscr: curses.window, prompt_row: int, prompt: str) -> str:
    """Read a string from the user, showing typed characters on screen."""
    buf = ""
    while True:
        stdscr.clear()
        # Caller is responsible for redrawing the game state before calling this.
        # We just show the input line.
        stdscr.addstr(prompt_row, 2, f"{prompt}: {buf}_")
        stdscr.refresh()
        key = _getch(stdscr)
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

        key = _getch(stdscr)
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
    translations_done: bool,
    feedback: str = "",
) -> None:
    screen.clear()
    level_config = LEVEL_CONFIGS[state.level]
    assert state.current_round is not None
    draw_header(screen, state)
    draw_shopping_list(screen, state.current_round, current_idx, level_config.use_units)
    highlight = curses.A_BOLD if translations_done else 0
    draw_price_list(
        screen, state.current_round, level_config, translations_done, highlight
    )

    running_total_cents = 0
    price_map = dict(state.current_round.price_list)
    for item in state.current_round.shopping_list:
        if state.current_round.correct.get(item.english):
            qty = state.current_round.quantities.get(item.english, 1)
            unit = price_map[item]
            running_total_cents += (unit.euros * 100 + unit.cents) * qty
    running_total = Price(running_total_cents // 100, running_total_cents % 100)
    draw_running_total(screen, running_total)
    draw_input(screen, input_prompt, input_buf, feedback)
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
        feedback = ""
        for idx, item in enumerate(round_.shopping_list):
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
                    feedback,
                )
                key = _getch(stdscr)
                if key in (curses.KEY_ENTER, 10, 13):
                    break
                elif key in (curses.KEY_BACKSPACE, 127, 8):
                    buf = buf[:-1]
                elif 32 <= key <= 126:
                    buf += chr(key)

            qty = round_.quantities.get(item.english, 1)
            use_qty = level_config.use_quantities
            use_units = level_config.use_units
            correct = record_answer(
                state, item, buf, qty, numbers if use_qty else None, use_units
            )
            round_.translations_given[item.english] = buf
            round_.correct[item.english] = correct
            eng = display_english(item, qty, use_units) if use_qty else item.english
            dutch = (
                expected_dutch(item, qty, numbers, use_units) if use_qty else item.dutch
            )
            if correct:
                feedback = f'Correct! "{eng}" is "{dutch}"'
            else:
                feedback = f'Wrong — "{eng}" is "{dutch}"'

        round_.phase = Phase.TOTAL
        # Total is only the sum of correctly-translated items
        price_map = dict(round_.price_list)
        total_cents = 0
        for item in round_.shopping_list:
            if round_.correct.get(item.english):
                qty = round_.quantities.get(item.english, 1)
                unit = price_map[item]
                total_cents += (unit.euros * 100 + unit.cents) * qty
        total = Price(total_cents // 100, total_cents % 100)

        # Euro part — reveal Dutch names on the price list now
        buf = ""
        while True:
            _draw_game(
                stdscr,
                screen,
                state,
                len(round_.shopping_list),
                "Total in Dutch (euros)",
                buf,
                True,
                feedback,
            )
            key = _getch(stdscr)
            if key in (curses.KEY_ENTER, 10, 13):
                break
            elif key in (curses.KEY_BACKSPACE, 127, 8):
                buf = buf[:-1]
            elif 32 <= key <= 126:
                buf += chr(key)

        euros_correct = check_euros(buf, total.euros, numbers)
        state.total_attempts += 1
        if euros_correct:
            state.correct_at_level += 1
            state.total_correct += 1
            feedback = f'Correct! "{total.euros}" is "{numbers[total.euros]}"'
        else:
            feedback = f'Wrong — "{total.euros}" is "{numbers[total.euros]}"'

        # Cents part (only if total has cents)
        if total.cents > 0:
            buf = ""
            while True:
                _draw_game(
                    stdscr,
                    screen,
                    state,
                    len(round_.shopping_list),
                    "Total in Dutch (cents)",
                    buf,
                    True,
                    feedback,
                )
                key = _getch(stdscr)
                if key in (curses.KEY_ENTER, 10, 13):
                    break
                elif key in (curses.KEY_BACKSPACE, 127, 8):
                    buf = buf[:-1]
                elif 32 <= key <= 126:
                    buf += chr(key)

            cents_correct = check_cents(buf, total.cents, numbers)
            state.total_attempts += 1
            if cents_correct:
                state.correct_at_level += 1
                state.total_correct += 1
                feedback = f'Correct! "{total.cents}" is "{numbers[total.cents]}"'
            else:
                feedback = f'Wrong — "{total.cents}" is "{numbers[total.cents]}"'

        round_.phase = Phase.FEEDBACK

        # Check advancement
        if can_advance(state):
            state.advance_available = True

        # Wait for next round or level advance
        while True:
            _draw_game(
                stdscr,
                screen,
                state,
                -1,
                "Press Enter for next round",
                "",
                True,
                feedback,
            )
            key = _getch(stdscr)
            if key == ord(".") and state.advance_available:
                state.level += 1
                state.correct_at_level = 0
                state.words_seen_at_level = set()
                state.advance_available = False
                break
            elif key in (curses.KEY_ENTER, 10, 13):
                break


def main() -> None:
    if "--freeplay" in sys.argv:
        for level in TRANSLATIONS_NEEDED:
            if TRANSLATIONS_NEEDED[level] is not None:
                TRANSLATIONS_NEEDED[level] = 1
    try:
        curses.wrapper(run_game)
    except (KeyboardInterrupt, _Quit):
        pass


if __name__ == "__main__":
    main()
