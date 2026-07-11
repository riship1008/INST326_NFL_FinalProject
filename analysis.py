import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

CHART_FILE = "team_analysis.png"


def build_dataframe(team):
    """Module 10: load every player's stats into a pandas DataFrame."""
    rows = []
    for player in team.roster:
        row = {"name": player.name, "position": player.position}
        row.update(player.stats)
        rows.append(row)

    df = pd.DataFrame(rows)
    return df.fillna(0)


def analyze_team(team):
    """
    Module 10: print summary statistics, aggregate by position, and save a
    bar chart of total touchdowns by player.
    """
    df = build_dataframe(team)

    print("\n--- Statistical Summary (describe) ---")
    numeric_columns = df.select_dtypes(include="number")
    print(numeric_columns.describe())

    print("\n--- Totals by Position (groupby) ---")
    print(df.groupby("position").sum(numeric_only=True))

    if "touchdowns" in df.columns:
        scorers = df[df["touchdowns"] > 0]
        if not scorers.empty:
            plt.figure(figsize=(10, 6))
            sns.barplot(data=scorers, x="touchdowns", y="name")
            plt.title(f"{team.name} - Touchdowns by Player")
            plt.tight_layout()
            plt.savefig(CHART_FILE)
            plt.close()
            print(f"\nChart saved to {CHART_FILE}")
        else:
            print("\nNo touchdowns scored yet - play a game first.")