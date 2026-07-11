# NFL Season & Stats Tracker

INST 326 final project — a menu-driven program that simulates managing an NFL
team through an 18-week season. Pulls real rosters and team records from
ESPN's API, tracks individual player stats week by week, and saves progress
to a local SQLite database.

## How to Run

```bash
python main.py
```

Tests:

```bash
python -m pytest test_stats.py -v
```

Install the packages you need first:

```bash
pip install requests pandas matplotlib seaborn pytest
```

## Features

- Pick any of the 32 real NFL franchises (records pulled live from ESPN)
- Loads the chosen team's real roster from ESPN
- Simulate weekly games — every player produces individual stats
- Leaderboards (top rushers, TD leader, top tacklers), filterable by position
- Player stat lines, season record, and a full recap after week 18
- pandas + seaborn stats breakdown with a saved chart
- Auto-saves after every game — pick up where you left off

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

## Data Source

Live NFL data (standings, rosters) comes from ESPN's free public API. See
[pseudo-r/Public-ESPN-API](https://github.com/pseudo-r/Public-ESPN-API)
for endpoint documentation.
