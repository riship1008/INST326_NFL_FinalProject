# NFL Season & Stats Tracker

INST 326 Final Project — a menu-driven Python program that simulates managing an
NFL franchise through a full 18-week regular season. Pulls real 2025 rosters and
team records from the ESPN API, tracks individual player stats week by week,
and persists progress to a local SQLite database.

## How to Run

```bash
python main.py
```

To run the test suite:

```bash
python -m pytest test_stats.py -v
```

## Requirements

- Python 3.10+
- `requests`, `pandas`, `matplotlib`, `seaborn`, `pytest`

## Features

- Pick any of the 32 real NFL franchises (records fetched live from ESPN)
- Loads the chosen team's real 45+ player roster from ESPN
- Simulate weekly games — every player produces individual stats
- View season leaderboards (top rushers, TD leader, top tacklers)
- Filter leaderboards by position (QB, RB, LB, etc.)
- View every player's stat line
- View record + full week-by-week season recap after week 18
- pandas + seaborn statistical analysis with saved chart
- SQLite auto-save after every game — pick up where you left off

## File Overview

| File | Purpose |
|------|---------|
| `main.py` | Menu loop and gameplay driver |
| `player.py` | Abstract `Player` base class + `OffensivePlayer` / `DefensivePlayer` subclasses |
| `team.py` | `Team` class holding roster, record, and game log |
| `roster.py` | CSV read/write + regex validation for names and jersey numbers |
| `api.py` | ESPN NFL API integration (standings and rosters) |
| `database.py` | SQLite save/load for the season |
| `analysis.py` | pandas describe/groupby + seaborn chart |
| `test_stats.py` | pytest test suite (13 tests) |

## Module Coverage

- **Module 1** — Functions, while loop menu, try/except for input and file errors
- **Module 2** — CSV file read (`load_roster`) and write (`save_roster_csv`)
- **Module 3** — pytest test file with 13 tests
- **Module 4** — `Player` and `Team` classes
- **Module 5** — dicts (stats), sets (unique positions), tuples (game log), frozensets (position groups as dict keys)
- **Module 6** — `sorted()` + lambda, `max()` + lambda, list/set/dict comprehensions, generator expressions
- **Module 7** — Abstract base class + inheritance + `super()`
- **Module 8** — Regex validation of names and jersey numbers
- **Module 9** — Git repo with `.gitignore` and commit history
- **Module 10** — pandas DataFrame, `.describe()`, `.groupby()`, seaborn barplot
- **Module 11** — SQLite CRUD with two tables (`season`, `player_stats`)
- **Module 12** — ESPN REST API via `requests.get()` with JSON parsing and error handling
