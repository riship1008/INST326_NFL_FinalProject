import random

from roster import load_roster, save_roster_csv, classify_position
from team import Team
from api import fetch_opponents, fetch_roster, pick_opponent
from database import save_game, load_game
from analysis import analyze_team

ROSTER_FILE = "roster.csv"
TOTAL_WEEKS = 18

# how many players at each position actually take the field on gameday.
# matches roughly what a real NFL team plays every week.
STARTERS_PER_POSITION = {
    "QB": 1, "RB": 2, "WR": 3, "TE": 1,
    "DL": 4, "LB": 3, "CB": 2, "S": 2,
}


def choose_franchise(teams):
    """
    Show the real NFL teams and let the user pick one as their franchise.

    Args:
        teams (list): (team_name, record) tuples for all 32 teams

    Returns:
        str: the franchise name the user picked
    """
    print("\n--- Choose Your Franchise ---")
    for index, (name, record) in enumerate(teams, start=1):
        print(f"{index}. {name} (2025 record: {record})")

    while True:
        try:
            choice = int(input("Pick your team by number: "))
            if 1 <= choice <= len(teams):
                return teams[choice - 1][0]
            print("That number isn't on the list, try again.")
        except ValueError:
            print("Please enter a valid number.")


def build_roster(franchise):
    """
    Try to fetch the real roster from ESPN, save it to CSV, then load it
    back through the CSV pipeline (regex validation + player subclass creation).
    Falls back to the existing roster.csv if the API call fails.

    Args:
        franchise (str): the franchise name to fetch a roster for

    Returns:
        list: OffensivePlayer/DefensivePlayer objects for the roster
    """
    api_roster = fetch_roster(franchise)
    if api_roster:
        save_roster_csv(api_roster, ROSTER_FILE)
    else:
        print("Could not fetch live roster - using saved roster file.")

    players = load_roster(ROSTER_FILE)
    # ESPN returns rosters alphabetically, so the same "first N per position"
    # would sit real stars every season. Shuffle so the depth chart varies.
    random.shuffle(players)
    return players


def simulate_game(team, teams, week):
    """
    Simulate one week: every player produces stats, an opponent is drawn from
    the API pool, and the result is recorded.

    Args:
        team (Team): the user's team
        teams (list): (team_name, record) tuples used as the opponent pool
        week (int): the current week number being simulated
    """
    opponent_name, opponent_record = pick_opponent(teams, exclude_team=team.name)

    # figure out who actually plays this week - only the top N per position
    by_position = {}
    for player in team.roster:
        by_position.setdefault(player.position, []).append(player)

    starters = []
    for position, count in STARTERS_PER_POSITION.items():
        starters.extend(by_position.get(position, [])[:count])

    # snapshot each starter's TD total before the game so we can count
    # only the touchdowns scored this week, not the running season total
    tds_before = {id(p): p.stats.get("touchdowns", 0) for p in starters}

    for player in starters:
        player.simulate_game()

    weekly_tds = sum(
        p.stats.get("touchdowns", 0) - tds_before[id(p)] for p in starters
    )
    team_score = weekly_tds * 7 + random.randint(0, 10)
    opponent_score = random.randint(10, 35)

    team.record_result(week, opponent_name, team_score, opponent_score)

    if team_score > opponent_score:
        result = "WON"
    elif team_score < opponent_score:
        result = "LOST"
    else:
        result = "TIED"
    print(f"\nWeek {week}: {team.name} vs {opponent_name} (2025 record: {opponent_record})")
    print(f"Final Score: {team_score} - {opponent_score}  ->  You {result}!")
    print(f"Season Record: {team.get_record()}")


def show_leaderboards(team):
    """
    Print rushing, touchdown, and tackle leaderboards for the team.

    Args:
        team (Team): the team whose roster stats should be ranked
    """
    print("\n--- Leaderboards ---")

    rushers = sorted(
        team.roster,
        key=lambda p: p.stats.get("rushing_yards", 0),
        reverse=True,
    )
    print("Top Rushers:")
    for player in rushers[:5]:
        print(f"  {player.name}: {player.stats.get('rushing_yards', 0)} rushing yards")

    scorers = [p for p in team.roster if "touchdowns" in p.stats]
    if scorers:
        td_totals = {p.name: p.stats["touchdowns"] for p in scorers if p.stats["touchdowns"] > 0}
        if td_totals:
            print(f"\nAll Touchdown Scorers ({len(td_totals)} players):")
            for name, tds in sorted(td_totals.items(), key=lambda item: item[1], reverse=True):
                print(f"  {name}: {tds} TDs")
            leader = max(scorers, key=lambda p: p.stats["touchdowns"])
            print(f"\nTouchdown Leader: {leader.name} ({leader.stats['touchdowns']} TDs)")

    defenders = sorted(
        [p for p in team.roster if "tackles" in p.stats],
        key=lambda p: p.stats["tackles"],
        reverse=True,
    )
    if defenders:
        print("\nTop Tacklers:")
        for player in defenders[:5]:
            print(f"  {player.name}: {player.stats['tackles']} tackles")


def show_position_leaderboard(team):
    """
    Show a leaderboard filtered down to a single position.

    Args:
        team (Team): the team whose roster should be filtered
    """
    available = sorted(team.get_positions())
    print("\n--- Filter Leaderboard by Position ---")
    print(f"Positions on roster: {', '.join(available)}")
    choice = input("Enter a position (e.g. QB, RB, WR, LB): ").strip().upper()

    filtered = [p for p in team.roster if p.position == choice]
    if not filtered:
        print(f"No players found at position {choice}.")
        return

    # sort by the stat that makes sense for that position group
    if choice in {"QB", "RB", "WR", "TE"}:
        filtered.sort(key=lambda p: p.stats.get("touchdowns", 0), reverse=True)
        print(f"\n{choice} Rankings by Touchdowns:")
        for p in filtered:
            print(f"  #{p.jersey} {p.name}: {p.stats.get('touchdowns', 0)} TDs")
    else:
        filtered.sort(key=lambda p: p.stats.get("tackles", 0), reverse=True)
        print(f"\n{choice} Rankings by Tackles:")
        for p in filtered:
            print(f"  #{p.jersey} {p.name}: {p.stats.get('tackles', 0)} tackles")


def show_player_stats(team):
    """
    Print each player's stat summary, grouped by offense/defense.

    Args:
        team (Team): the team whose players should be listed
    """
    print("\n--- Player Stats ---")
    for player in team.roster:
        group = classify_position(player.position)
        print(f"[{group}] {player.get_stat_summary()}")


def show_record(team, week):
    """
    Print the current record, or a full recap once the season ends.

    Args:
        team (Team): the team whose record should be shown
        week (int): the upcoming week number
    """
    print(f"\n{team.name} Record: {team.get_record()} (through week {week - 1})")
    if week > TOTAL_WEEKS:
        print("\n=== SEASON RECAP (Week 18 complete) ===")
        for game in team.game_log:
            game_week, opponent, team_score, opp_score = game
            if team_score > opp_score:
                outcome = "W"
            elif team_score < opp_score:
                outcome = "L"
            else:
                outcome = "T"
            print(f"  Week {game_week}: {outcome} vs {opponent} ({team_score}-{opp_score})")


def show_menu():
    print("\n1. Simulate Next Game")
    print("2. View Leaderboards")
    print("3. Filter Leaderboard by Position")
    print("4. View Player Stats")
    print("5. View Record / Season Recap")
    print("6. Statistical Analysis")
    print("7. Save Season")
    print("8. EXIT")
    print("---")


def main():
    print("=== NFL Season & Stats Tracker ===")

    teams = fetch_opponents()

    saved = load_game()
    if saved is not None:
        resume = input("A saved season was found. Load it? (y/n): ").strip().lower()
    else:
        resume = "n"

    if resume == "y" and saved is not None:
        team, week = saved
        print(f"Loaded {team.name} at week {week}.")
    else:
        franchise = choose_franchise(teams)
        players = build_roster(franchise)
        team = Team(franchise)
        for player in players:
            team.add_player(player)
        week = 1
        print(f"\nYou are now managing the {team.name}!")
        print(f"Roster loaded: {len(team.roster)} players")

    while True:
        show_menu()
        choice = input("Choose an option between 1-8: ").strip()

        if choice == "1":
            if week > TOTAL_WEEKS:
                print("The 18-week season is over. Check your recap in option 5.")
            else:
                simulate_game(team, teams, week)
                week += 1
                # auto-save after every game so progress is never lost
                save_game(team, week)
        elif choice == "2":
            show_leaderboards(team)
        elif choice == "3":
            show_position_leaderboard(team)
        elif choice == "4":
            show_player_stats(team)
        elif choice == "5":
            show_record(team, week)
        elif choice == "6":
            analyze_team(team)
        elif choice == "7":
            save_game(team, week)
        elif choice == "8":
            save_game(team, week)
            print("Season saved. Goodbye!")
            break
        else:
            print("Invalid option chosen, please try again.")


if __name__ == "__main__":
    main()