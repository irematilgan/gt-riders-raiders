# Riders vs Raiders Game Simulation

LLM agents play the two-player base game of RIDERS vs RAIDERS through a game
engine. Their play is compared with reference players and with the equilibrium of
a reduced version of the game.

**Picking up the work?** Start with [docs/PLAN.md](docs/PLAN.md): it says what is
done and what comes next. The conditions the results depend on are in
[docs/ASSUMPTIONS.md](docs/ASSUMPTIONS.md), the reasons for rule choices in
[docs/DECISIONS.md](docs/DECISIONS.md), and the engine is explained in [docs/ENGINE.md](docs/ENGINE.md).

## Setup

Python 3.10 or later. The engine has no dependencies.

```
pip install -e ".[dev]"
pytest
```

## Usage

```
python -m riders_raiders show heuristic random --seed 1
python -m riders_raiders match heuristic random --deals 500
```

`show` prints one game move by move. `match` plays each deal twice with the seats
swapped. `--max-card` and `--hand-size` select a smaller game.

`main.py` is a separate check that an OpenAI key works. It needs
`pip install -e ".[llm]"` and `OPENAI_API_KEY` in a `.env` file, which git ignores.
