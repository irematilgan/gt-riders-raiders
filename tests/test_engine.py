import random
from dataclasses import replace

import pytest

from riders_raiders.captures import Capture
from riders_raiders.cards import to_cards, to_mask
from riders_raiders.engine import (
    EndReason,
    Give,
    IllegalAction,
    LayDown,
    Rules,
    deal,
    initial_state,
    legal_actions,
    payoff,
    score,
    step,
    winner,
)
from riders_raiders.observation import observe

A_HAND = [2, 3, 5, 17, 23, 8, 9, 12, 15, 20, 25]
B_HAND = [11, 13, 19, 4, 6, 10, 14, 18, 21, 22, 24]
A, B = 0, 1


def play(state, *actions):
    for action in actions:
        state = step(state, action)
    return state


def test_worked_example():
    """The opening documented in the project notes, up to the pause."""
    s = initial_state(A_HAND, B_HAND, [7, 16])
    assert (s.turn, s.actions_left) == (A, 1)

    s = step(s, Capture((7,), (8, 15)))
    assert (s.turn, s.actions_left, score(s, A)) == (B, 2, 2)
    assert to_cards(s.table) == (16,)

    s = step(s, Capture((14, 16), (11, 13)))
    assert (s.turn, s.actions_left, score(s, B), s.table) == (B, 1, 2, 0)

    s = play(s, LayDown(4), Give(25))
    assert (s.turn, s.actions_left, s.idle_turns) == (A, 1, 0)

    s = step(s, Capture((4, 12), (2, 5)))
    assert (score(s, A), s.table, s.turn, s.actions_left) == (4, 0, B, 1)

    s = step(s, LayDown(6))
    assert s.awaiting_give and s.to_act == A
    assert to_cards(s.hands[A]) == (2, 3, 5, 8, 9, 15, 17, 20, 23)
    assert to_cards(s.hands[B]) == (10, 11, 13, 18, 19, 21, 22, 24, 25)
    assert to_cards(s.loot[A]) == (4, 7, 12)
    assert to_cards(s.loot[B]) == (14, 16)


def test_starter_is_lowest_rider_in_a_hand():
    assert initial_state([4, 5], [3, 6], [2]).turn == 1


def test_only_the_second_player_gets_a_double_opening():
    s = initial_state(A_HAND, B_HAND, [7, 16])
    s = play(s, LayDown(25), Give(24))
    assert (s.turn, s.actions_left) == (B, 2)
    s = play(s, LayDown(22), Give(23), LayDown(21), Give(20))
    assert (s.turn, s.actions_left) == (A, 1)
    s = play(s, LayDown(17), Give(18))
    assert (s.turn, s.actions_left) == (B, 1)


def test_stalemate_after_four_idle_turns_with_double_opening_as_one():
    s = initial_state(A_HAND, B_HAND, [7, 16])
    laid = 0
    while not s.end:
        s = step(s, next(a for a in legal_actions(s) if not isinstance(a, Capture)))
        laid += not s.awaiting_give
    # Turns A, B (two actions), A, B: five uses of option B.
    assert (s.end, s.idle_turns, laid) == (EndReason.STALEMATE, 4, 5)
    assert payoff(s, A) == 0


def test_capture_resets_idle_turns_even_if_followed_by_option_b():
    s = initial_state(A_HAND, B_HAND, [7, 16])
    s = play(s, LayDown(25), Give(24))
    assert s.idle_turns == 1
    s = play(s, Capture((14, 16), (11, 13)), LayDown(4), Give(9))
    assert s.idle_turns == 0


def test_laying_down_the_last_card_ends_the_game():
    s = step(initial_state([2], [3, 4], [6]), LayDown(2))
    assert s.end is EndReason.EMPTY_HAND
    assert not s.awaiting_give


def test_giving_the_last_card_ends_the_game():
    s = play(initial_state([2, 5], [4], [6]), LayDown(5), Give(4))
    assert s.end is EndReason.EMPTY_HAND


def test_capturing_own_last_card():
    s = step(initial_state([2], [5, 6], [4, 8, 9]), Capture((2,), (4, 8)))
    assert (s.end, score(s, 0)) == (EndReason.EMPTY_HAND, 2)
    assert (payoff(s, 0), payoff(s, 1)) == (1, -1)


def test_capturing_a_whole_faction_ends_the_game():
    # 2 * 3 = 6 is the only Raider in play.
    s = step(initial_state([2, 3], [5], [6]), Capture((6,), (2, 3)))
    assert s.end is EndReason.FACTION_CAPTURED


def test_tie_breaks_on_raiders_then_draw():
    s = replace(initial_state([3], [5], [4]), end=EndReason.STALEMATE)
    by_raiders = replace(s, loot=(to_mask([7]), to_mask([8, 9])))
    assert score(by_raiders, 0) == score(by_raiders, 1)
    assert winner(by_raiders) == 1
    assert winner(replace(s, loot=(to_mask([7, 8]), to_mask([11, 9])))) is None


def test_illegal_actions_are_rejected():
    s = initial_state(A_HAND, B_HAND, [7, 16])
    for action in (Capture((7,), (5, 12)), LayDown(4), Give(2), Capture((8,), (3, 5))):
        with pytest.raises(IllegalAction):
            step(s, action)


@pytest.mark.parametrize("rules", [Rules(), Rules(max_card=12, hand_size=4)])
def test_invariants_and_perfect_information_in_random_games(rules):
    rng = random.Random(1)
    for _ in range(100):
        s = deal(rules, rng)
        while not s.end:
            places = [*s.hands, s.table, *s.loot]
            assert sum(p.bit_count() for p in places) == len(rules.deck)
            assert sum(places) == s.deck == to_mask(rules.deck)
            for player in (0, 1):
                obs = observe(s, player)
                assert len(obs.unseen()) == obs.opponent_hand_size
                assert obs.infer_state() == s
            s = step(s, rng.choice(legal_actions(s)))
        assert payoff(s, 0) == -payoff(s, 1)
        assert legal_actions(s) == []
