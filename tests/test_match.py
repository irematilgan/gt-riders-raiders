import random

from riders_raiders.match import play_game, play_match
from riders_raiders.engine import Rules, deal, step
from riders_raiders.players import HeuristicPlayer, RandomPlayer


def players():
    return HeuristicPlayer(random.Random(1)), RandomPlayer(random.Random(2))


def test_record_replays_to_the_same_result():
    record = play_game(deal(Rules(), random.Random(3)), players())
    state = record.start
    for move in record.moves:
        assert state.to_act == move.player
        state = step(state, move.action)
    assert state == record.final


def test_match_is_reproducible_and_balanced():
    first, again = (play_match(*players(), deals=10, seed=4) for _ in range(2))
    assert first == again
    assert first.games == first.wins + first.losses + first.draws == 20


def test_heuristic_beats_random():
    assert play_match(*players(), deals=50, seed=5).mean_payoff > 0.5
