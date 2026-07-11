import random
import requests

# ESPN's public NFL endpoints used below (standings + team roster) are free
# and require no API key. Endpoint reference: github.com/pseudo-r/Public-ESPN-API

FALLBACK_OPPONENTS = [
    ("Dallas Cowboys", "0-0"),
    ("Green Bay Packers", "0-0"),
    ("Kansas City Chiefs", "0-0"),
    ("San Francisco 49ers", "0-0"),
    ("Buffalo Bills", "0-0"),
]

TEAM_IDS = {}

POSITION_MAP = {
    "QB": "QB",
    "RB": "RB", "FB": "RB", "HB": "RB",
    "WR": "WR",
    "TE": "TE",
    "DE": "DL", "DT": "DL", "NT": "DL",
    "OLB": "LB", "ILB": "LB", "MLB": "LB", "LB": "LB",
    "CB": "CB", "DB": "CB",
    "FS": "S", "SS": "S", "S": "S", "SAF": "S",
}


def fetch_opponents(season=2025):
    """
    Call the public ESPN NFL standings API (no key required) and return a
    list of (team_name, record) tuples. Falls back to a hardcoded list if
    the request fails. Also populates TEAM_IDS for roster lookups.

    Args:
        season (int): the NFL season year to pull standings for

    Returns:
        list: (team_name, record) tuples for all 32 teams
    """
    url = f"https://site.api.espn.com/apis/v2/sports/football/nfl/standings?season={season}"

    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        data = response.json()

        opponents = []
        for conference in data.get("children", []):
            for entry in conference.get("standings", {}).get("entries", []):
                name = entry["team"]["displayName"]
                team_id = entry["team"]["id"]
                record = next(
                    (s["displayValue"] for s in entry["stats"] if s.get("type") == "total"),
                    "0-0",
                )
                opponents.append((name, record))
                TEAM_IDS[name] = team_id

        if not opponents:
            raise ValueError("no opponents returned")
        return opponents

    except Exception as e:
        print(f"API Error: {e} - using fallback opponent list")
        return FALLBACK_OPPONENTS


def fetch_roster(team_name):
    """
    Fetch a real NFL team's roster from the ESPN API and return a list of
    dicts with name, position (mapped to our 8 groups), and jersey.

    Args:
        team_name (str): the franchise name, must match a name returned
            by fetch_opponents so its team ID is already known

    Returns:
        list: dicts with name/position/jersey keys, or None if the
        request fails or the team has no stored ID
    """
    team_id = TEAM_IDS.get(team_name)
    if not team_id:
        return None

    url = f"https://site.api.espn.com/apis/site/v2/sports/football/nfl/teams/{team_id}/roster"

    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        data = response.json()

        players = []
        for group in data.get("athletes", []):
            group_name = group.get("position", "")
            if group_name not in ("offense", "defense"):
                continue

            for athlete in group.get("items", []):
                raw_pos = athlete.get("position", {}).get("abbreviation", "")
                mapped_pos = POSITION_MAP.get(raw_pos)
                if not mapped_pos:
                    continue

                jersey = athlete.get("jersey", "")
                if not jersey:
                    continue

                name = athlete.get("displayName", "")
                if not name:
                    continue

                players.append({
                    "name": name,
                    "position": mapped_pos,
                    "jersey": jersey,
                })

        return players if players else None

    except Exception as e:
        print(f"Roster API Error: {e}")
        return None


def pick_opponent(opponents, exclude_team=None):
    """
    Return a random (name, record) tuple from the opponent pool, skipping the
    user's own team so they never play themselves.

    Args:
        opponents (list): (team_name, record) tuples to pick from
        exclude_team (str): team name to exclude from the pool

    Returns:
        tuple: (team_name, record) for the randomly chosen opponent
    """
    pool = [team for team in opponents if team[0] != exclude_team]
    return random.choice(pool)