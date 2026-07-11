class Team:
    """
    Represents the user's team: its name, roster, record, and game log.
    """

    def __init__(self, name):
        """Create a team with an empty roster and a 0-0 record."""
        self.name = name
        self.roster = []
        self.wins = 0
        self.losses = 0
        # Module 5: each completed game is stored as an immutable tuple
        self.game_log = []

    def add_player(self, player):
        """Add a Player object to the roster."""
        self.roster.append(player)

    def get_positions(self):
        """Return the set of unique positions on the roster (Module 5: set)."""
        return {player.position for player in self.roster}

    def record_result(self, week, opponent, team_score, opponent_score):
        """
        Save a finished game as a (week, opponent, team_score, opp_score)
        tuple and update the win/loss record.
        """
        self.game_log.append((week, opponent, team_score, opponent_score))
        if team_score > opponent_score:
            self.wins += 1
        else:
            self.losses += 1

    def get_record(self):
        """Return the team's record as a 'W-L' string."""
        return f"{self.wins}-{self.losses}"