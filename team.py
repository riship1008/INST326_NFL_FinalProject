class Team:
    """
    Represents the user's team: its name, roster, record, and game log.
    """

    def __init__(self, name):
        """
        Create a team with an empty roster and a 0-0 record.

        Args:
            name (str): the franchise name (e.g. "Kansas City Chiefs")
        """
        self.name = name
        self.roster = []
        self.wins = 0
        self.losses = 0
        self.game_log = []

    def add_player(self, player):
        """
        Add a Player object to the roster.

        Args:
            player (Player): an OffensivePlayer or DefensivePlayer instance
        """
        self.roster.append(player)

    def get_positions(self):
        """
        Return the set of unique positions on the roster.

        Returns:
            set: unique position abbreviations currently on the roster
        """
        return {player.position for player in self.roster}

    def record_result(self, week, opponent, team_score, opponent_score):
        """
        Save a finished game and update the win/loss record.

        Args:
            week (int): the week number the game was played
            opponent (str): the opposing team's name
            team_score (int): the user's team score
            opponent_score (int): the opposing team's score
        """
        self.game_log.append((week, opponent, team_score, opponent_score))
        if team_score > opponent_score:
            self.wins += 1
        elif team_score < opponent_score:
            self.losses += 1
        # tie: neither wins nor losses gets incremented

    def get_record(self):
        """
        Return the team's record as a 'W-L' string.

        Returns:
            str: win-loss record formatted like "5-3"
        """
        return f"{self.wins}-{self.losses}"