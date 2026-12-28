"""Every capture equation that exists for a deck, computed once per deck.

Whether a capture is legal in a given state then reduces to bitmask tests on the
active player's hand and the table (see ``legal_captures``).
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, field
from functools import lru_cache
from itertools import combinations

from .cards import is_red, to_mask


@dataclass(frozen=True)
class Capture:
    """Option A. Two captures are equal when they use and take the same cards.

    ``equation`` is only for display: the same cards can satisfy more than one
    equation, and the choice between them has no effect on the game.
    """

    targets: tuple[int, ...]
    factors: tuple[int, ...]
    equation: str = field(compare=False, default="")

    def __str__(self) -> str:
        return f"capture {', '.join(map(str, self.targets))} with {self.equation}"


@dataclass(frozen=True)
class _Pattern:
    capture: Capture
    involved: int
    # A black card equal to the result of a double capture. If the player can
    # reach it, it must be taken too, so this smaller capture is unavailable.
    must_be_absent: int


def _results(a: int, b: int, operators: str) -> Iterator[tuple[int, str]]:
    """Results of combining two different cards, larger one first."""
    hi, lo = max(a, b), min(a, b)
    if "+" in operators:
        yield hi + lo, f"{hi} + {lo}"
    if "-" in operators:
        yield hi - lo, f"{hi} - {lo}"
    if "*" in operators:
        yield hi * lo, f"{hi} * {lo}"
    if "/" in operators and hi % lo == 0:
        yield hi // lo, f"{hi} / {lo}"


@lru_cache(maxsize=None)
def _patterns(deck: int) -> tuple[_Pattern, ...]:
    cards = [n for n in range(deck.bit_length()) if deck >> n & 1]
    reds = {n for n in cards if is_red(n)}
    blacks = {n for n in cards if not is_red(n)}
    patterns = []

    def add(targets: tuple[int, ...], factors: tuple[int, ...], equation: str, absent: int = 0):
        targets, factors = tuple(sorted(targets)), tuple(sorted(factors))
        patterns.append(
            _Pattern(Capture(targets, factors, equation), to_mask(targets + factors), absent)
        )

    # One Rider from two Raiders.
    for pair in combinations(sorted(blacks), 2):
        for value, text in _results(*pair, "+-/"):
            if value in reds:
                add((value,), pair, f"{text} = {value}")

    # One Raider from two Riders.
    red_results: dict[int, list[tuple[tuple[int, int], str]]] = {}
    for pair in combinations(sorted(reds), 2):
        for value, text in _results(*pair, "+-*"):
            red_results.setdefault(value, []).append((pair, text))
            if value in blacks:
                add((value,), pair, f"{text} = {value}")

    # Two Raiders whose combination equals a combination of two Riders, plus the
    # Raider equal to the common result when there is one.
    for pair in combinations(sorted(blacks), 2):
        for value, text in _results(*pair, "+-*/"):
            for red_pair, red_text in red_results.get(value, ()):
                equation = f"{red_text} = {text} = {value}"
                if value in blacks and value not in pair:
                    add(pair + (value,), red_pair, equation)
                    add(pair, red_pair, equation, absent=1 << value)
                else:
                    add(pair, red_pair, equation)
    return tuple(patterns)


@lru_cache(maxsize=1 << 16)
def legal_captures(deck: int, hand: int, table: int) -> tuple[Capture, ...]:
    """Captures open to a player holding ``hand``, without duplicates."""
    if not table:
        return ()
    reach = hand | table
    found = {
        p.capture: None
        for p in _patterns(deck)
        if p.involved & ~reach == 0 and p.involved & table and not p.must_be_absent & reach
    }
    return tuple(found)
