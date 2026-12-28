"""Rules of the two-player base game (options A and B, no liberation).

``step`` is a pure function from a state and a legal action to the next state, so
the same code serves matches, tests and game-tree search.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, replace
from enum import Enum
from typing import Union

from .captures import Capture, legal_captures
from .cards import is_red, points, to_cards, to_mask

STALL_LIMIT = 4  # 2 x number of players


class IllegalAction(ValueError):
    """The action is not legal in the current state."""


@dataclass(frozen=True)
class LayDown:
    """Option B, first half: put a hand card face up on the table."""

    card: int

    def __str__(self) -> str:
        return f"lay down {self.card}"


@dataclass(frozen=True)
class Give:
    """Option B, second half: the opponent hands over a card of their choice."""

    card: int

    def __str__(self) -> str:
        return f"give {self.card}"


Action = Union[Capture, LayDown, Give]


class EndReason(str, Enum):
    EMPTY_HAND = "empty hand"
    FACTION_CAPTURED = "faction captured"
    STALEMATE = "stalemate"


@dataclass(frozen=True)
class Rules:
    """Deck and deal. Smaller values give the reduced games used for solving."""

    max_card: int = 25
    hand_size: int = 11

    def __post_init__(self):
        if self.hand_size < 1 or 2 * self.hand_size > len(self.deck):
            raise ValueError("the deck is too small for two hands of this size")

    @property
    def deck(self) -> tuple[int, ...]:
        return tuple(range(2, self.max_card + 1))


@dataclass(frozen=True)
class State:
    """Complete game state. All card sets are bitmasks (see ``cards``)."""

    deck: int
    hands: tuple[int, int]
    table: int
    loot: tuple[int, int] = (0, 0)
    turn: int = 0  # whose turn it is
    actions_left: int = 1  # including the one in progress
    awaiting_give: bool = False  # the opponent of ``turn`` must now give a card
    opening_pending: bool = True  # the second player's double turn is still to come
    captured_this_turn: bool = False
    idle_turns: int = 0  # completed consecutive turns without a capture
    end: EndReason | None = None

    @property
    def to_act(self) -> int:
        """The player who makes the next decision."""
        return 1 - self.turn if self.awaiting_give else self.turn


def deal(rules: Rules, rng: random.Random) -> State:
    """Shuffle and deal, again if no hand holds a Rider (nobody could start)."""
    while True:
        cards = list(rules.deck)
        rng.shuffle(cards)
        n = rules.hand_size
        hands = (cards[:n], cards[n : 2 * n])
        if any(is_red(c) for hand in hands for c in hand):
            return initial_state(hands[0], hands[1], cards[2 * n :])


def initial_state(hand0, hand1, table) -> State:
    """Start from a given deal. The lowest Rider held in a hand moves first."""
    cards = [*hand0, *hand1, *table]
    if len(set(cards)) != len(cards):
        raise ValueError("a card was dealt twice")
    in_hands = [(card, player) for player, hand in enumerate((hand0, hand1)) for card in hand]
    starter = min((card, player) for card, player in in_hands if is_red(card))[1]
    return State(
        deck=to_mask(cards),
        hands=(to_mask(hand0), to_mask(hand1)),
        table=to_mask(table),
        turn=starter,
    )


def legal_actions(state: State) -> list[Action]:
    if state.end:
        return []
    hand = state.hands[state.to_act]
    if state.awaiting_give:
        return [Give(card) for card in to_cards(hand)]
    captures = legal_captures(state.deck, hand, state.table)
    return [*captures, *(LayDown(card) for card in to_cards(hand))]


def step(state: State, action: Action) -> State:
    """Apply an action, or raise ``IllegalAction`` and leave the state as it was."""
    if state.end:
        raise IllegalAction("the game is over")
    if action not in legal_actions(state):
        raise IllegalAction(f"{action} is not legal here")

    me = state.to_act
    hands = list(state.hands)

    if isinstance(action, Capture):
        taken = to_mask(action.targets)
        hands[me] &= ~taken
        loot = list(state.loot)
        loot[me] |= taken
        state = replace(
            state,
            hands=tuple(hands),
            table=state.table & ~taken,
            loot=tuple(loot),
            captured_this_turn=True,
        )
        if not hands[me]:
            return replace(state, end=EndReason.EMPTY_HAND)
        if _faction_captured(state):
            return replace(state, end=EndReason.FACTION_CAPTURED)
        return _finish_action(state)

    card = 1 << action.card
    hands[me] &= ~card
    if isinstance(action, LayDown):
        state = replace(state, hands=tuple(hands), table=state.table | card, awaiting_give=True)
        return state if hands[me] else replace(state, awaiting_give=False, end=EndReason.EMPTY_HAND)

    hands[1 - me] |= card
    state = replace(state, hands=tuple(hands), awaiting_give=False)
    return _finish_action(state) if hands[me] else replace(state, end=EndReason.EMPTY_HAND)


def _faction_captured(state: State) -> bool:
    left = {is_red(card) for card in to_cards(state.hands[0] | state.hands[1] | state.table)}
    return len(left) < 2


def _finish_action(state: State) -> State:
    if state.actions_left > 1:
        return replace(state, actions_left=state.actions_left - 1)
    idle = 0 if state.captured_this_turn else state.idle_turns + 1
    if idle >= STALL_LIMIT:
        return replace(state, idle_turns=idle, end=EndReason.STALEMATE)
    return replace(
        state,
        turn=1 - state.turn,
        actions_left=2 if state.opening_pending else 1,
        opening_pending=False,
        captured_this_turn=False,
        idle_turns=idle,
    )


def score(state: State, player: int) -> int:
    return sum(points(card) for card in to_cards(state.loot[player]))


def winner(state: State) -> int | None:
    """Leader by score, then by Raiders captured; ``None`` if both are equal."""
    keys = [
        (score(state, p), sum(not is_red(card) for card in to_cards(state.loot[p])))
        for p in (0, 1)
    ]
    if keys[0] == keys[1]:
        return None
    return 0 if keys[0] > keys[1] else 1


def payoff(state: State, player: int) -> int:
    """Zero-sum utility at the end of the game: +1 win, -1 loss, 0 draw."""
    if not state.end:
        raise ValueError("the game is not over")
    leader = winner(state)
    return 0 if leader is None else 1 if leader == player else -1
