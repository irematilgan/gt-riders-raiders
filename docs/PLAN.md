# Plan and status

Update the status and "Next" in the same pull request as the work itself.

| Step | Dates | Result | Status |
|---|---|---|---|
| 1. Rules and engine | 28 Dec – 3 Jan | Tested engine, random and heuristic players | Ready for review |
| 2. Equilibrium | 4 – 10 Jan | Solved reduced game, equilibrium player | Not started |
| 3. LLM players | 11 – 15 Jan | Prompts, Ollama and OpenAI support, illegal-move policy, pilot run | Not started |
| 4. Experiments and report | 16 – 22 Jan | Results, charts, report and slides | Not started |
| Buffer | 23 – 24 Jan | Final fixes | |

Deadline: 25 January 2027. Steps 2 and 3 depend only on step 1, so two people can
work on them in parallel.

## Next

**Step 2.** The two-player game has perfect information after the deal (see
[DECISIONS.md](DECISIONS.md), D1), so backward induction applies.

1. Write a solver over `engine.State`: minimax with a transposition table and
   alpha-beta pruning, using `legal_actions`, `step` and `payoff`.
2. Find the largest `Rules(max_card, hand_size)` it can solve in reasonable time.
3. Check it against plain minimax on very small games.
4. Wrap it as a player using `Observation.infer_state()`, and measure the random
   and heuristic players against it.

**Step 3.** Implement the `Player` interface (`players.py`) with an LLM behind it.
The prompt is built from an `Observation`. `step` raises `IllegalAction`, on which
the retry policy can be built. Log every rejected proposal.

- Most games run on local models through Ollama. The available machine has 16 GB of
  RAM and an 8 GB GPU.
- Paid API calls must stop at a hard spending cap enforced in code.
