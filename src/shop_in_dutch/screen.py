from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    import curses


class Screen(Protocol):
    def addstr(self, row: int, col: int, text: str, attr: int = 0) -> None: ...
    def getmaxyx(self) -> tuple[int, int]: ...
    def clear(self) -> None: ...
    def refresh(self) -> None: ...


class FakeScreen:
    """2D character grid for snapshot tests. Ignores colour attributes."""

    def __init__(self, rows: int = 24, cols: int = 80) -> None:
        self.rows = rows
        self.cols = cols
        self._grid: list[list[str]] = [[" "] * cols for _ in range(rows)]

    def addstr(self, row: int, col: int, text: str, attr: int = 0) -> None:
        for i, ch in enumerate(text):
            c = col + i
            if 0 <= row < self.rows and 0 <= c < self.cols:
                self._grid[row][c] = ch

    def getmaxyx(self) -> tuple[int, int]:
        return self.rows, self.cols

    def clear(self) -> None:
        self._grid = [[" "] * self.cols for _ in range(self.rows)]

    def refresh(self) -> None:
        pass  # no-op in tests

    def render(self) -> str:
        """Return the grid as a string with trailing whitespace stripped per line."""
        return "\n".join("".join(row).rstrip() for row in self._grid).rstrip()


class CursesScreen:
    """Thin wrapper around a curses window."""

    def __init__(self, stdscr: curses.window) -> None:
        self._stdscr = stdscr

    def addstr(self, row: int, col: int, text: str, attr: int = 0) -> None:
        try:
            self._stdscr.addstr(row, col, text, attr)
        except Exception:
            pass  # ignore writes outside terminal bounds

    def getmaxyx(self) -> tuple[int, int]:
        return self._stdscr.getmaxyx()

    def clear(self) -> None:
        self._stdscr.clear()

    def refresh(self) -> None:
        self._stdscr.refresh()
