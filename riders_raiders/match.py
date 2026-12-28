"""Playing games and duplicate matches between two players."""

from __future__ import annotations

import random
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass

from .engine import Rules, State, deal, payoff, score, step
from .observation import Move, observe
from .players import Player


@dataclass(frozen=True)
class GameRecord:
    """Everything needed to replay a game."""

    start: State
    moves: tuple[Move, ...]
    final: State


def play_game(
    start: State,
    players: tuple[Player, Player],
    on_move: Callable[[State, Move, State], None] | None = None,
) -> GameRecord:
    """Play to the end. A player that returns an illegal action raises ``IllegalAction``."""
    state, history = start, ()
    while not state.end:
        actor = state.to_act
        move = Move(actor, players[actor].choose(observe(state, actor, history)))
        after = step(state, move.action)
        if on_move:
            on_move(state, move, after)
        state, history = after, (*history, move)
    return GameRecord(start, history, state)


@dataclass(frozen=True)
class MatchResult:
    games: int
    wins: int  # by the first player
    losses: int
    draws: int
    mean_payoff: float
    mean_lead: float  # points, first player minus second
    starter_mean_payoff: float
    end_reasons: dict[str, int]
    mean_decisions: float


def play_match(first: Player, second: Player, deals: int, seed: int, rules: Rules = Rules()) -> MatchResult:
    """Play every deal twice with seats swapped, so luck of the deal cancels out."""
    if deals < 1:
        raise ValueError("a match needs at least one deal")
    rng = random.Random(seed)
    outcomes, leads, starter, decisions = [], [], [], []
    reasons: Counter[str] = Counter()
    for _ in range(deals):
        start = deal(rules, rng)
        for seat in (0, 1):
            seats = (first, second) if seat == 0 else (second, first)
            record = play_game(start, seats)
            final = record.final
            outcomes.append(payoff(final, seat))
            leads.append(score(final, seat) - score(final, 1 - seat))
            starter.append(payoff(final, start.turn))
            decisions.append(len(record.moves))
            reasons[final.end.value] += 1
    n = len(outcomes)
    return MatchResult(
        games=n,
        wins=outcomes.count(1),
        losses=outcomes.count(-1),
        draws=outcomes.count(0),
        mean_payoff=sum(outcomes) / n,
        mean_lead=sum(leads) / n,
        starter_mean_payoff=sum(starter) / n,
        end_reasons=dict(reasons),
        mean_decisions=sum(decisions) / n,
    )
