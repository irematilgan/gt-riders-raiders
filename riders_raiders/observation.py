"""What a player is allowed to see."""

from __future__ import annotations

from dataclasses import dataclass

from .cards import is_red, to_cards, to_mask
from .engine import Action, State, legal_actions


@dataclass(frozen=True)
class Move:
    """One entry of the history.

    Both players see every move in full. A card given under option B is face
    down, but with two players the giver and the receiver are the only ones here.
    """

    player: int
    action: Action


@dataclass(frozen=True)
class Observation:
    """One player's view. It never contains the opponent's hand directly."""

    player: int
    deck: tuple[int, ...]
    hand: tuple[int, ...]
    table: tuple[int, ...]
    my_loot: tuple[int, ...]
    opponent_loot: tuple[int, ...]
    opponent_hand_size: int
    # Mandatory declarations: the opponent has announced holding none of a type.
    opponent_has_no_riders: bool
    opponent_has_no_raiders: bool
    my_turn: bool  # False when giving a card during the opponent's turn
    actions_left: int
    awaiting_give: bool
    opening_pending: bool
    captured_this_turn: bool
    idle_turns: int
    history: tuple[Move, ...]
    legal_actions: tuple[Action, ...]

    def unseen(self) -> tuple[int, ...]:
        """Cards whose place this player does not see directly."""
        seen = {*self.hand, *self.table, *self.my_loot, *self.opponent_loot}
        return tuple(card for card in self.deck if card not in seen)

    def infer_state(self) -> State:
        """Rebuild the complete state from this view alone.

        With two players the whole deck is dealt, so the unseen cards are exactly
        the opponent's hand. The game therefore has perfect information after the
        deal, even though hands are held privately.
        """
        me, other = self.player, 1 - self.player
        hands, loot = [0, 0], [0, 0]
        hands[me], hands[other] = to_mask(self.hand), to_mask(self.unseen())
        loot[me], loot[other] = to_mask(self.my_loot), to_mask(self.opponent_loot)
        return State(
            deck=to_mask(self.deck),
            hands=tuple(hands),
            table=to_mask(self.table),
            loot=tuple(loot),
            turn=me if self.my_turn else other,
            actions_left=self.actions_left,
            awaiting_give=self.awaiting_give,
            opening_pending=self.opening_pending,
            captured_this_turn=self.captured_this_turn,
            idle_turns=self.idle_turns,
        )


def observe(state: State, player: int, history: tuple[Move, ...] = ()) -> Observation:
    other = 1 - player
    opponent_types = {is_red(card) for card in to_cards(state.hands[other])}
    return Observation(
        player=player,
        deck=to_cards(state.deck),
        hand=to_cards(state.hands[player]),
        table=to_cards(state.table),
        my_loot=to_cards(state.loot[player]),
        opponent_loot=to_cards(state.loot[other]),
        opponent_hand_size=state.hands[other].bit_count(),
        opponent_has_no_riders=True not in opponent_types,
        opponent_has_no_raiders=False not in opponent_types,
        my_turn=state.turn == player,
        actions_left=state.actions_left,
        awaiting_give=state.awaiting_give,
        opening_pending=state.opening_pending,
        captured_this_turn=state.captured_this_turn,
        idle_turns=state.idle_turns,
        history=history,
        legal_actions=tuple(legal_actions(state)) if state.to_act == player else (),
    )
