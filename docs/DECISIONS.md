# Decisions

Each entry says what was chosen, why, and what would change if it were revisited.

## D1. The two-player game is treated as perfect information

All 24 cards are dealt: 11 to each hand and 2 to the table. A player who knows the
deck can subtract the cards they see and obtain the opponent's exact hand. A card
given under option B is face down, but its giver and receiver are the only players.
So after the deal, neither player is uncertain about anything.

This corrects the working notes, which describe the two-player game as one of
hidden information and beliefs. Consequences:

- After a deal, the game is finite, sequential, deterministic and zero-sum (D2).
  Backward induction gives a **pure** subgame-perfect equilibrium, and the deal has
  a unique value: win, draw or loss for the starter under perfect play.
- Mixed strategies, belief updating and sequential equilibrium are not needed.
- Whether an LLM *notices* that the hand can be deduced is something to measure:
  the observation does not state the deduced hand.

Setting some cards aside unseen would create real hidden information. That is a
candidate rule modification for the experiments, and is not implemented.

## D2. Utility is +1 for a win, −1 for a loss, 0 for a draw

This makes the game zero-sum. Raw points are not zero-sum, because the game can end
with cards uncaptured. Point leads are still reported as a secondary measure.

## D3. A full tie is a draw

Higher score wins, then more Raiders captured. The rulebook stops there, so equality
on both is a draw.

## D4. The double opening counts as one turn for the anti-stall rule

The rulebook states the limit as four consecutive turns without a capture, and also
as four consecutive uses of option B. These differ only when the double opening is
involved. Turns are counted, so five uses of option B can precede a stalemate.

## D5. A matching third Raider is always captured (open)

In a double capture such as 5 + 19 = 4 × 6 = 24, the 24 is taken as well whenever it
is in hand or on the table. The rulebook says it "becomes loot too" on p. 15 but
"can be captured too" on p. 18. The p. 15 wording is followed, so the player cannot
decline it. This is still to be confirmed.

## D6. A deal in which neither hand holds a Rider is redealt

The rulebook does not cover it. It cannot happen in the full two-player game, only in
some reduced ones.

## D7. Option C (liberation) is out of scope

Without it, captured cards never return, so every game is finite.
