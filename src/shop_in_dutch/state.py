from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


@dataclass(frozen=True, order=True)
class Price:
    euros: int
    cents: int  # 0–99

    def __add__(self, other: Price) -> Price:
        total = self.euros * 100 + self.cents + other.euros * 100 + other.cents
        return Price(total // 100, total % 100)


@dataclass(frozen=True)
class GroceryItem:
    english: str
    english_plural: str
    dutch: str
    dutch_plural: str
    unit_english: str | None
    unit_english_plural: str | None
    unit_dutch: str | None
    unit_dutch_plural: str | None


class Phase(Enum):
    TRANSLATING = "translating"
    TOTAL = "total"
    FEEDBACK = "feedback"


@dataclass
class Round:
    shopping_list: list[GroceryItem]
    price_list: list[tuple[GroceryItem, Price]]
    translations_given: dict[str, str]
    correct: dict[str, bool]
    total_price: Price
    phase: Phase
    quantities: dict[str, int] = field(default_factory=dict)


@dataclass
class GameState:
    level: int = 1
    correct_at_level: int = 0
    total_correct: int = 0
    total_attempts: int = 0
    words_seen_at_level: set[str] = field(default_factory=set)
    current_round: Round | None = None
    advance_available: bool = False
