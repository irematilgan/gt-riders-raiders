"""Cards and card sets.

A card is its number. A set of cards is an int bitmask in which bit ``n`` stands
for card ``n``, so states are small, hashable and cheap to copy.
"""

from __future__ import annotations

from collections.abc import Iterable


def is_red(card: int) -> bool:
    """Riders (red) are the primes; every other card is a Raider (black)."""
    return card >= 2 and all(card % d for d in range(2, int(card**0.5) + 1))


def points(card: int) -> int:
    return 2 if is_red(card) else 1


def to_mask(cards: Iterable[int]) -> int:
    mask = 0
    for card in cards:
        mask |= 1 << card
    return mask


def to_cards(mask: int) -> tuple[int, ...]:
    """Cards in the set, in increasing order."""
    cards = []
    while mask:
        low = mask & -mask
        cards.append(low.bit_length() - 1)
        mask ^= low
    return tuple(cards)
