import random
from abc import ABC, abstractmethod


class Player(ABC):
    """
    Abstract base class for a football player.

    Every player has a name, a position, a jersey number, and a stats
    dictionary. Subclasses must define how a game is simulated and how the
    stat summary is printed.
    """

    def __init__(self, name, position, jersey):
        """
        Store the shared player details and start with empty stats.

        Args:
            name (str): the player's full name
            position (str): the player's position abbreviation (e.g. QB, LB)
            jersey (int): the player's jersey number
        """
        self.name = name
        self.position = position
        self.jersey = jersey
        self.stats = {}

    @abstractmethod
    def simulate_game(self):
        """Generate one game's worth of stats and add them to the total."""
        pass

    @abstractmethod
    def get_stat_summary(self):
        """
        Build a readable one-line summary of this player's stats.

        Returns:
            str: formatted stat line including jersey, name, and stats
        """
        pass


class OffensivePlayer(Player):
    """An offensive player tracking passing, rushing, receiving, and TDs."""

    def __init__(self, name, position, jersey):
        """Set up an offensive player with offense-specific stat keys."""
        super().__init__(name, position, jersey)
        self.stats = {
            "passing_yards": 0,
            "rushing_yards": 0,
            "receiving_yards": 0,
            "touchdowns": 0,
        }

    def simulate_game(self):
        """Add randomized offensive production based on the position."""
        if self.position == "QB":
            self.stats["passing_yards"] += random.randint(150, 400)
            self.stats["rushing_yards"] += random.randint(0, 40)
            self.stats["touchdowns"] += random.randint(0, 2)
        elif self.position == "RB":
            self.stats["rushing_yards"] += random.randint(20, 150)
            self.stats["receiving_yards"] += random.randint(0, 60)
            self.stats["touchdowns"] += random.randint(0, 1)
        else:  # WR / TE
            self.stats["receiving_yards"] += random.randint(10, 130)
            self.stats["touchdowns"] += random.randint(0, 1)

    def get_stat_summary(self):
        """
        Build the offensive stat line for this player.

        Returns:
            str: jersey, name, position, and passing/rushing/receiving/TD totals
        """
        return (
            f"#{self.jersey} {self.name} ({self.position}) - "
            f"Pass: {self.stats['passing_yards']} | "
            f"Rush: {self.stats['rushing_yards']} | "
            f"Rec: {self.stats['receiving_yards']} | "
            f"TD: {self.stats['touchdowns']}"
        )


class DefensivePlayer(Player):
    """A defensive player tracking tackles and interceptions."""

    def __init__(self, name, position, jersey):
        """Set up a defensive player with defense-specific stat keys."""
        super().__init__(name, position, jersey)
        self.stats = {
            "tackles": 0,
            "interceptions": 0,
        }

    def simulate_game(self):
        """Add randomized defensive production for the game."""
        self.stats["tackles"] += random.randint(0, 8)
        if random.random() < 0.15:
            self.stats["interceptions"] += 1

    def get_stat_summary(self):
        """
        Build the defensive stat line for this player.

        Returns:
            str: jersey, name, position, and tackle/interception totals
        """
        return (
            f"#{self.jersey} {self.name} ({self.position}) - "
            f"Tackles: {self.stats['tackles']} | "
            f"INT: {self.stats['interceptions']}"
        )