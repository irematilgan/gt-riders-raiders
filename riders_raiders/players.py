"""Reference players. A player maps an observation to one of its legal actions."""

from __future__ import annotations

import random
from typing import Protocol

from .captures import legal_captures
from .cards import points
from .engine import Action, State, payoff, score, step
from .observation import Observation


class Player(Protocol):
    name: str

    def choose(self, obs: Observation) -> Action: ...


class RandomPlayer:
    """Uniform over legal actions."""

    name = "random"

    def __init__(self, rng: random.Random):
        self.rng = rng

    def choose(self, obs: Observation) -> Action:
        return self.rng.choice(obs.legal_actions)


class HeuristicPlayer:
    """Looks one action ahead and scores the resulting position.

    Value of a position for me = my lead in points
        + the best single capture I would have there
        - the best single capture the opponent would have there,
    where only the player who acts next counts in full and the other counts half,
    because the position may change before their turn. A finished game is worth
    more than any unfinished one if won, and less if lost. Ties break at random.
    """

    name = "heuristic"

    def __init__(self, rng: random.Random):
        self.rng = rng

    def choose(self, obs: Observation) -> Action:
        state = obs.infer_state()
        values = [self._value(step(state, a), obs.player) for a in obs.legal_actions]
        best = max(values)
        return self.rng.choice([a for a, v in zip(obs.legal_actions, values) if v == best])

    @staticmethod
    def _value(state: State, me: int) -> float:
        lead = score(state, me) - score(state, 1 - me)
        if state.end:
            return 1000 * payoff(state, me) + lead

        # During option B the capture opportunities belong to whoever moves once
        # the card has been given.
        if state.awaiting_give and state.actions_left == 1:
            next_player = 1 - state.turn
        else:
            next_player = state.turn

        def threat(player: int) -> float:
            captures = legal_captures(state.deck, state.hands[player], state.table)
            best = max((sum(map(points, c.targets)) for c in captures), default=0)
            return best if player == next_player else best / 2

        return lead + threat(me) - threat(1 - me)


PLAYERS = {cls.name: cls for cls in (RandomPlayer, HeuristicPlayer)}
