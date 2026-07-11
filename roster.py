import csv
import re
from player import OffensivePlayer, DefensivePlayer

# Module 5: frozensets group the positions, and are used as dict keys below
OFFENSE = frozenset({"QB", "RB", "WR", "TE"})
DEFENSE = frozenset({"DL", "LB", "CB", "S"})

POSITION_GROUPS = {
    OFFENSE: "Offense",
    DEFENSE: "Defense",
}


def classify_position(position):
    """Return 'Offense' or 'Defense' for a position using the frozenset groups."""
    for group, label in POSITION_GROUPS.items():
        if position in group:
            return label
    return "Unknown"


def is_valid_name(name):
    """Module 8: a name must be at least two words of letters/hyphens/apostrophes."""
    return re.match(r"^[A-Za-z.'\-]+( [A-Za-z.'\-]+)+$", name)


def is_valid_jersey(jersey):
    """Module 8: a jersey number must be 1 or 2 digits (0-99)."""
    return re.match(r"^\d{1,2}$", jersey)


def save_roster_csv(player_data, file_path):
    """
    Module 2: write player data (from the ESPN API) to a CSV file so it can
    be loaded back on future runs.
    """
    with open(file_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["name", "position", "jersey"])
        writer.writeheader()
        writer.writerows(player_data)
    print(f"Roster saved to {file_path} ({len(player_data)} players)")


def load_roster(file_path):
    """
    Read the roster CSV, validate each row with regex, and build the
    matching Player subclass objects. Invalid rows are skipped with a message.
    """
    players = []

    # Module 1: try/except handles missing or unreadable roster files
    try:
        with open(file_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                name = row["name"].strip()
                position = row["position"].strip()
                jersey = row["jersey"].strip()

                if not is_valid_name(name):
                    print(f"Skipping row - invalid name: {name}")
                    continue
                if not is_valid_jersey(jersey):
                    print(f"Skipping {name} - invalid jersey number: {jersey}")
                    continue

                # Module 7: build the correct subclass based on the position group
                if position in OFFENSE:
                    players.append(OffensivePlayer(name, position, int(jersey)))
                elif position in DEFENSE:
                    players.append(DefensivePlayer(name, position, int(jersey)))
                else:
                    print(f"Skipping {name} - unknown position: {position}")
    except FileNotFoundError:
        print(f"Error: roster file '{file_path}' not found. Returning empty roster.")
        return []
    except IOError as e:
        print(f"Error reading roster file: {e}")
        return []

    return players