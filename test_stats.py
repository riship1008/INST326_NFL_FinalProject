import os

from player import OffensivePlayer, DefensivePlayer
from team import Team
from roster import is_valid_name, is_valid_jersey, classify_position, save_roster_csv, load_roster


def test_offensive_player_starts_at_zero():
    """A new offensive player should start with all stats at 0."""
    player = OffensivePlayer("Jake Thompson", "QB", 7)
    assert player.stats["passing_yards"] == 0
    assert player.stats["touchdowns"] == 0


def test_simulate_game_increases_stats():
    """Simulating a game should not lower a player's total stats."""
    player = OffensivePlayer("Marcus Lee", "RB", 28)
    player.simulate_game()
    assert player.stats["rushing_yards"] >= 0
    assert player.stats["touchdowns"] >= 0


def test_defensive_player_stat_keys():
    """A defensive player should track tackles and interceptions."""
    player = DefensivePlayer("Greg Sullivan", "LB", 54)
    assert "tackles" in player.stats
    assert "interceptions" in player.stats


def test_team_record_updates_on_win():
    """Recording a win should increase the win count and log the game."""
    team = Team("Test Team")
    team.record_result(1, "Rivals", 21, 14)
    assert team.wins == 1
    assert team.losses == 0
    assert team.game_log[0] == (1, "Rivals", 21, 14)


def test_team_record_updates_on_loss():
    """Recording a loss should increase the loss count."""
    team = Team("Test Team")
    team.record_result(1, "Rivals", 10, 24)
    assert team.wins == 0
    assert team.losses == 1


def test_unique_positions_is_a_set():
    """get_positions should return a set of the roster's unique positions."""
    team = Team("Test Team")
    team.add_player(OffensivePlayer("A B", "QB", 1))
    team.add_player(OffensivePlayer("C D", "QB", 2))
    team.add_player(DefensivePlayer("E F", "LB", 3))
    assert team.get_positions() == {"QB", "LB"}


def test_valid_name_accepts_two_words():
    """A proper first and last name should validate."""
    assert is_valid_name("Jake Thompson")


def test_valid_name_rejects_numbers():
    """A name with digits should not validate."""
    assert not is_valid_name("Jake2 Thompson")


def test_valid_jersey_range():
    """Jersey numbers must be one or two digits."""
    assert is_valid_jersey("7")
    assert is_valid_jersey("58")
    assert not is_valid_jersey("100")


def test_classify_position():
    """Positions should map to the correct offense/defense group."""
    assert classify_position("QB") == "Offense"
    assert classify_position("S") == "Defense"
    assert classify_position("XX") == "Unknown"


def test_valid_name_handles_real_nfl_names():
    """Real NFL names with hyphens, suffixes, and apostrophes should validate."""
    assert is_valid_name("Felix Anudike-Uzomah")
    assert is_valid_name("Kenneth Walker III")
    assert is_valid_name("Vincent Anthony Jr.")


def test_roster_csv_round_trip():
    """Data saved to CSV and loaded back should produce the right players."""
    test_file = "test_roster_tmp.csv"
    data = [
        {"name": "Patrick Mahomes", "position": "QB", "jersey": "15"},
        {"name": "Chris Jones", "position": "DL", "jersey": "95"},
    ]
    save_roster_csv(data, test_file)
    players = load_roster(test_file)
    os.remove(test_file)

    assert len(players) == 2
    assert players[0].name == "Patrick Mahomes"
    assert players[1].position == "DL"


def test_load_roster_handles_missing_file():
    """Loading a nonexistent file should return an empty list, not crash."""
    players = load_roster("this_file_does_not_exist.csv")
    assert players == []


def test_simulated_game_score_is_realistic():
    """
    A single simulated game should produce a reasonable football score, not a
    number that keeps growing every week because season totals leaked in.
    """
    from unittest.mock import patch
    from main import simulate_game

    team = Team("Test Team")
    for i in range(20):
        team.add_player(OffensivePlayer(f"Off {i} X", "QB", i + 1))
    for i in range(20):
        team.add_player(DefensivePlayer(f"Def {i} Y", "LB", i + 30))

    fake_opponents = [("Fake Rivals", "0-0"), ("Fake Team", "0-0")]

    # play three weeks in a row and confirm scores stay in a sane range
    for week in range(1, 4):
        with patch("main.pick_opponent", return_value=("Fake Rivals", "0-0")):
            simulate_game(team, fake_opponents, week)
        our_score = team.game_log[-1][2]
        assert our_score <= 100, f"Week {week} score was {our_score}, too high"