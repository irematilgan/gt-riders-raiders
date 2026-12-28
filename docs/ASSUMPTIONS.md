# Assumptions and conditions

Everything the engine, the analysis and the experiments take for granted. Results
hold only under these conditions, so the report should state them. Reasons for the
rule choices are in [DECISIONS.md](DECISIONS.md).

**Status:** *Rulebook* = stated there. *Chosen* = our choice where the rulebook is
silent or unclear. *Open* = chosen for now, still to be confirmed. *Planned* = a
condition for work that is not implemented yet.

## Game

| # | Assumption | Status |
|---|---|---|
| A1 | Two players, cards 2–25, 11 cards each, 2 on the table | Rulebook |
| A2 | Options A and B only; option C (liberation) is excluded (D7) | Chosen |
| A3 | The holder of the lowest Rider in any hand starts, with one action; the other player's first turn has two | Rulebook |
| A4 | The double opening counts as one turn for the anti-stall limit of four (D4) | Chosen |
| A5 | In a double capture, a reachable third Raider equal to the result must be taken (D5) | **Open** |
| A6 | Equal score and equal Raiders captured is a draw (D3) | Chosen |
| A7 | A deal with no Rider in either hand is redealt; only possible in reduced games (D6) | Chosen |

## Game theory

| # | Assumption | Status |
|---|---|---|
| B1 | Utility is +1 win, −1 loss, 0 draw, so the game is zero-sum (D2) | Chosen |
| B2 | Both players know the deck and the rules, and remember all public moves | Chosen |
| B3 | Under B2 and A1 the game has perfect information after the deal (D1) | Follows |
| B4 | The equilibrium is computed for a reduced deck. It is not claimed to be the equilibrium of the full game | Planned |

## Experiments

| # | Condition | Status |
|---|---|---|
| C1 | Every deal is played twice with seats swapped, from a recorded seed | Implemented |
| C2 | The engine alone decides legality; an illegal proposal never changes the state | Implemented |
| C3 | Players are not told that the opponent's hand can be deduced | Implemented |
| C4 | Illegal proposals from LLMs are logged and handled by one fixed policy | Planned |
| C5 | Most games use local models through Ollama that fit 16 GB of RAM and an 8 GB GPU | Planned |
| C6 | Paid API calls stop at a spending cap enforced in code | Planned |

When an assumption changes, update this table, the matching entry in DECISIONS.md and
the tests together, and rerun any results that depended on it.
