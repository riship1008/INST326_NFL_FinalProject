import sqlite3
from player import OffensivePlayer, DefensivePlayer
from roster import OFFENSE
from team import Team

DB_FILE = "season.sqlite"


def setup_database(cursor):
    """
    Create the season and player_stats tables if they don't exist.

    Args:
        cursor (sqlite3.Cursor): open cursor for the season database
    """
    # create season table to hold the single active save slot
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS season (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            team_name TEXT,
            wins INTEGER,
            losses INTEGER,
            current_week INTEGER
        )
        """
    )
    # create player_stats table to hold each player's saved totals
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS player_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            position TEXT,
            jersey INTEGER,
            passing_yards INTEGER,
            rushing_yards INTEGER,
            receiving_yards INTEGER,
            touchdowns INTEGER,
            tackles INTEGER,
            interceptions INTEGER
        )
        """
    )


def save_game(team, current_week):
    """
    Write the current season and every player's stats to SQLite.
    Uses a single save slot, so old rows are cleared before writing.

    Args:
        team (Team): the team whose roster and record should be saved
        current_week (int): the week number to resume from on load
    """
    connection = sqlite3.connect(DB_FILE)
    cursor = connection.cursor()
    setup_database(cursor)

    cursor.execute("DELETE FROM season")
    cursor.execute("DELETE FROM player_stats")

    cursor.execute(
        "INSERT INTO season (team_name, wins, losses, current_week) VALUES (?, ?, ?, ?)",
        (team.name, team.wins, team.losses, current_week),
    )

    for player in team.roster:
        stats = player.stats
        cursor.execute(
            """
            INSERT INTO player_stats
            (name, position, jersey, passing_yards, rushing_yards,
             receiving_yards, touchdowns, tackles, interceptions)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                player.name,
                player.position,
                player.jersey,
                stats.get("passing_yards", 0),
                stats.get("rushing_yards", 0),
                stats.get("receiving_yards", 0),
                stats.get("touchdowns", 0),
                stats.get("tackles", 0),
                stats.get("interceptions", 0),
            ),
        )

    connection.commit()
    connection.close()
    print("Season saved to disk.")


def load_game():
    """
    Rebuild the Team and its players from SQLite.

    Returns:
        tuple: (Team, current_week) if a save exists, otherwise None
    """
    connection = sqlite3.connect(DB_FILE)
    cursor = connection.cursor()
    setup_database(cursor)

    season_row = cursor.execute(
        "SELECT team_name, wins, losses, current_week FROM season"
    ).fetchone()

    if season_row is None:
        connection.close()
        return None

    team_name, wins, losses, current_week = season_row
    team = Team(team_name)
    team.wins = wins
    team.losses = losses

    player_rows = cursor.execute(
        """
        SELECT name, position, jersey, passing_yards, rushing_yards,
               receiving_yards, touchdowns, tackles, interceptions
        FROM player_stats
        """
    ).fetchall()

    for row in player_rows:
        name, position, jersey = row[0], row[1], row[2]
        if position in OFFENSE:
            player = OffensivePlayer(name, position, jersey)
            player.stats = {
                "passing_yards": row[3],
                "rushing_yards": row[4],
                "receiving_yards": row[5],
                "touchdowns": row[6],
            }
        else:
            player = DefensivePlayer(name, position, jersey)
            player.stats = {
                "tackles": row[7],
                "interceptions": row[8],
            }
        team.add_player(player)

    connection.close()
    return team, current_week