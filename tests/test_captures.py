from riders_raiders.captures import legal_captures
from riders_raiders.cards import is_red, to_mask

DECK_2P = to_mask(range(2, 26))
DECK_3P = to_mask(range(2, 38))


def taken(deck, hand, table):
    """(targets, factors) of every legal capture."""
    return {(c.targets, c.factors) for c in legal_captures(deck, to_mask(hand), to_mask(table))}


def test_two_player_deck_colours():
    assert [n for n in range(2, 26) if is_red(n)] == [2, 3, 5, 7, 11, 13, 17, 19, 23]


def test_rulebook_page_19():
    found = taken(DECK_3P, [5, 19, 14, 26], [7, 12, 16, 24, 35])
    assert ((12,), (5, 7)) in found
    assert ((12,), (7, 19)) in found
    assert ((35,), (5, 7)) in found
    assert ((24,), (5, 19)) in found
    assert ((26,), (7, 19)) in found
    assert ((12, 14, 26), (7, 19)) in found
    assert ((19,), (16, 35)) in found
    # 14 = 19 - 5 would use hand cards only.
    assert ((14,), (5, 19)) not in found


def test_colour_constraints():
    found = taken(DECK_2P, [2, 5, 6, 10, 12, 22], [7, 16])
    assert ((7,), (5, 12)) not in found
    assert ((7,), (2, 5)) not in found
    assert ((16,), (6, 10)) not in found
    assert ((6,), (16, 22)) not in found
    assert ((12,), (5, 7)) in found


def test_division_must_be_exact():
    assert ((3,), (4, 12)) in taken(DECK_2P, [4, 12], [3])
    assert ((3,), (4, 14)) not in taken(DECK_2P, [4, 14], [3])


def test_matching_result_card_is_taken_too():
    four_cards = ((4, 6), (5, 19))
    with_24 = ((4, 6, 24), (5, 19))
    assert taken(DECK_2P, [5, 19, 4], [6]) == {four_cards}
    assert with_24 in taken(DECK_2P, [5, 19, 4, 24], [6])
    assert four_cards not in taken(DECK_2P, [5, 19, 4, 24], [6])


def test_matching_result_card_can_be_the_only_table_card():
    assert ((4, 6, 24), (5, 19)) in taken(DECK_2P, [5, 19, 4, 6], [24])


def test_matching_prime_result_is_not_taken():
    found = taken(DECK_2P, [2, 5, 12], [3, 4])
    assert ((4, 12), (2, 5)) in found
    assert all(set(targets) != {3, 4, 12} for targets, _ in found)


def test_result_equal_to_an_operand_is_not_a_third_card():
    # 7 - 3 = 8 - 4 = 4: the 4 is already used in the equation.
    assert ((4, 8), (3, 7)) in taken(DECK_2P, [3, 7, 8], [4])


def test_empty_table_allows_no_capture():
    assert taken(DECK_2P, range(2, 26), []) == set()
