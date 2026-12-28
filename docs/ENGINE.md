# Engine

| Module | Contents |
|---|---|
| `cards.py` | Colours, points, card sets as bitmasks |
| `captures.py` | All capture equations of a deck, and which are legal now |
| `engine.py` | `State`, `deal`, `legal_actions`, `step`, `winner`, `payoff` |
| `observation.py` | What one player sees |
| `players.py` | Player interface, random and heuristic players |
| `match.py` | One game, and matches with seats swapped |

## State and transitions

`State` is immutable and `step(state, action)` returns a new one. That allows
the same rules to serve both matches and tree search, and makes a state usable as a
transposition-table key.

Option B is two decisions by two players, so it is two transitions:

```
capture ───────────────────────────────► end of action
lay down ──► opponent gives a card ────► end of action
```

`State.to_act` is the player who decides next, which is the opponent while a card is
awaited. End conditions are checked after every transition, so the game can stop
between the two halves of option B.

## Legal captures

A set of cards is an integer whose bit *n* stands for card *n*. The equations of a
deck never change, so all of them are enumerated once: 978 for cards 2–25. For a
player with hand *H* and table *T*, an equation involving the cards *E* is legal when

- `E & ~(H | T) == 0`: every card is within reach, and
- `E & T != 0`: at least one is on the table.

Double captures with a reachable third Raider must include it (D5). Two equations
over the same targets and factors count as one action.

## Observations

`Observation` leaves out the opponent's hand. `infer_state()` rebuilds the full state
from it, and a test confirms the result is exact at every position of random games.
That is the executable form of decision D1.

## Reference players

- **Random**: uniform over legal actions.
- **Heuristic**: tries each action and values the resulting position as its point
  lead, plus its own best available capture, minus the opponent's. The capture of the
  player who does not move next counts half. Finished games dominate. The formula is
  a reasonable baseline, not an optimal strategy.

## Baseline results

1,000 deals each, seats swapped, seed 0 (`match <first> <second> --deals 1000`).

| Match | Wins | Losses | Draws | Mean payoff | Starter's mean payoff | Decisions per game |
|---|---|---|---|---|---|---|
| random vs random | 921 | 922 | 157 | -0.001 | -0.111 | 23.3 |
| heuristic vs random | 1914 | 56 | 30 | +0.929 | -0.013 | 18.8 |
| heuristic vs heuristic | 943 | 913 | 144 | +0.015 | +0.004 | 19.8 |
