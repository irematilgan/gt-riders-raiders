"""Command line: ``python -m riders_raiders show`` or ``... match``."""

from __future__ import annotations

import argparse
import random

from .cards import to_cards
from .engine import Rules, deal, score, winner
from .match import play_game, play_match
from .players import PLAYERS


def _cards(mask: int) -> str:
    return " ".join(map(str, to_cards(mask))) or "-"


def show(args, rules: Rules, players) -> None:
    start = deal(rules, random.Random(args.seed))
    names = [f"P{i} ({p.name})" for i, p in enumerate(players)]
    for i in (0, 1):
        print(f"{names[i]} hand: {_cards(start.hands[i])}")
    print(f"Table: {_cards(start.table)}\n{names[start.turn]} starts\n")

    def on_move(_, move, after):
        print(
            f"{names[move.player]}: {move.action}   "
            f"[table: {_cards(after.table)} | score {score(after, 0)}-{score(after, 1)}]"
        )

    final = play_game(start, players, on_move).final
    who = winner(final)
    print(f"\nEnd: {final.end.value}. " + ("Draw." if who is None else f"{names[who]} wins."))


def match(args, rules: Rules, players) -> None:
    r = play_match(*players, deals=args.deals, seed=args.seed, rules=rules)
    print(f"{args.first} vs {args.second}: {r.games} games ({args.deals} deals, seats swapped)")
    print(f"wins {r.wins}, losses {r.losses}, draws {r.draws}")
    print(f"mean payoff {r.mean_payoff:+.3f}, mean lead {r.mean_lead:+.2f} points")
    print(f"mean payoff of the starting player {r.starter_mean_payoff:+.3f}")
    print(f"mean decisions per game {r.mean_decisions:.1f}, endings {r.end_reasons}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="riders_raiders")
    commands = parser.add_subparsers(required=True)
    for run, text in ((show, "print one game"), (match, "play many games")):
        sub = commands.add_parser(run.__name__, help=text)
        sub.set_defaults(run=run)
        sub.add_argument("first", choices=PLAYERS)
        sub.add_argument("second", choices=PLAYERS)
        sub.add_argument("--seed", type=int, default=0)
        sub.add_argument("--max-card", type=int, default=25)
        sub.add_argument("--hand-size", type=int, default=11)
        if run is match:
            sub.add_argument("--deals", type=int, default=500)
    args = parser.parse_args()
    players = tuple(
        PLAYERS[name](random.Random(f"{args.seed}-{seat}"))
        for seat, name in enumerate((args.first, args.second))
    )
    args.run(args, Rules(args.max_card, args.hand_size), players)


if __name__ == "__main__":
    main()
