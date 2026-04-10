import math

from mmr.core.interfaces import SkillEvaluationInterface
from mmr.core.models import PlayerObject, RatingObject, TeamInMatchObject
from mmr.utils.math_helpers import calculate_mean_correction, calculate_variance_correction


class TrueSkillV2(SkillEvaluationInterface):
    """Implementation of the TrueSkill V2 skill evaluation algorithm."""

    BETA = 0.03
    DRAW_MARGIN = 0

    def update_ratings(self, teams_in_match: list[TeamInMatchObject]) -> list[PlayerObject]:
        """Update the ratings of the players based on the match results.

        This method performs the following steps:
        1. Sort the teams in the match by their result position.
        2. Iterate through adjacent teams (i, i+1) and calculate the "surprise" (mean difference)
            and "information gain" (sigma correction) for each pair of teams.
        3. Map team-level corrections back to individual players based on their variance contribution.
        4. Calculate the new ratings for each player based on the deltas.

        Args:
            teams_in_match (list[TeamInMatchObject]): The teams in the match.
        """
        teams_in_match_sorted = sorted(teams_in_match, key=lambda x: x.team_match_position)
        player_mu_deltas, player_sigma_deltas = self._initialize_player_delta_containers(
            teams_in_match=teams_in_match_sorted
        )

        self._calculate_player_deltas(
            teams_in_match_sorted=teams_in_match_sorted,
            player_mu_deltas=player_mu_deltas,
            player_sigma_deltas=player_sigma_deltas,
        )

        return [
            self._update_player_rating(
                player=player, player_mu_deltas=player_mu_deltas, player_sigma_deltas=player_sigma_deltas
            )
            for team in teams_in_match_sorted
            for player in team.team_players
        ]

    def _initialize_player_delta_containers(
        self, teams_in_match: list[TeamInMatchObject]
    ) -> tuple[dict[int, float], dict[int, float]]:
        """Initialize player delta containers."""
        player_mu_deltas = {player.player_id: 0.0 for team in teams_in_match for player in team.team_players}
        player_sigma_deltas = {player.player_id: 1.0 for team in teams_in_match for player in team.team_players}
        return player_mu_deltas, player_sigma_deltas

    def _calculate_player_deltas(
        self,
        teams_in_match_sorted: list[TeamInMatchObject],
        player_mu_deltas: dict[int, float],
        player_sigma_deltas: dict[int, float],
    ) -> None:
        """Calculate per-player mu and sigma deltas across adjacent team pairs.

        The function iterates over each neighboring pair of teams (i, i+1) in match
        order and computes team-level mean/variance corrections from their rating
        difference. Those corrections are then distributed to each player based on
        their variance contribution to the team uncertainty:
            - Team i players receive positive mu direction (winner side in the pair)
            - Team i+1 players receive negative mu direction (loser side in the pair)

        Updates are accumulated in place in the provided delta containers.
        """
        for i in range(len(teams_in_match_sorted) - 1):
            team_sigma_difference = self._calculate_team_sigma_difference(
                team_i=teams_in_match_sorted[i],
                team_j=teams_in_match_sorted[i + 1],
            )
            team_i_mean_correction, team_i_variance_correction = self._calculate_team_corrections(
                team_i=teams_in_match_sorted[i],
                team_j=teams_in_match_sorted[i + 1],
                team_sigma_difference=team_sigma_difference,
            )

            for player in teams_in_match_sorted[i].team_players:
                self._calculate_player_corrections(
                    player=player,
                    player_mu_deltas=player_mu_deltas,
                    player_sigma_deltas=player_sigma_deltas,
                    team_sigma_difference=team_sigma_difference,
                    team_i_mean_correction=team_i_mean_correction,
                    team_i_variance_correction=team_i_variance_correction,
                    mu_direction=1,
                )

            for player in teams_in_match_sorted[i + 1].team_players:
                self._calculate_player_corrections(
                    player=player,
                    player_mu_deltas=player_mu_deltas,
                    player_sigma_deltas=player_sigma_deltas,
                    team_sigma_difference=team_sigma_difference,
                    team_i_mean_correction=team_i_mean_correction,
                    team_i_variance_correction=team_i_variance_correction,
                    mu_direction=-1,
                )

    def _calculate_team_sigma_difference(self, team_i: TeamInMatchObject, team_j: TeamInMatchObject) -> float:
        """Calculate the sigma difference between two teams.

        Sigma difference is the scaling factor to determine:
            - How big is the mean (mu) correction
            - How much does the standard deviation (sigma) shrink
            - How confident the matchmaker is in the result
        """
        return math.sqrt(team_i.team_rating.rating_sigma**2 + team_j.team_rating.rating_sigma**2 + (2 * self.BETA**2))

    def _calculate_team_corrections(
        self, team_i: TeamInMatchObject, team_j: TeamInMatchObject, team_sigma_difference: float
    ) -> tuple[float, float]:
        """Calculate the mean and variance corrections for a team rating."""
        team_mu_difference = team_i.team_rating.rating_mu - team_j.team_rating.rating_mu
        team_i_mean_correction = calculate_mean_correction(
            difference_mu=team_mu_difference,
            difference_sigma=team_sigma_difference,
            draw_margin=self.DRAW_MARGIN,
        )
        team_i_variance_correction = calculate_variance_correction(
            difference_mu=team_mu_difference,
            difference_sigma=team_sigma_difference,
            draw_margin=self.DRAW_MARGIN,
        )
        return team_i_mean_correction, team_i_variance_correction

    def _calculate_player_corrections(
        self,
        player: PlayerObject,
        player_mu_deltas: dict[int, float],
        player_sigma_deltas: dict[int, float],
        team_sigma_difference: float,
        team_i_mean_correction: float,
        team_i_variance_correction: float,
        mu_direction: int,
    ) -> tuple[float, float]:
        """Calculate the player corrections for a player rating.

        The function calculates three components:
        1. variance_ratio: The measure of how much of the team's uncertainty is attributed to the player
        2. mu_correction: The adjustment to the player's mean rating, based on the team's mean correction.
            Player with higher variance will have a larger correction (mu changes more).
        3. sigma_correction: The adjustment to the player's standard deviation, based on the team's variance correction.
            Player with higher variance will have a larger correction (sigma shrinks more)
        """
        variance_ratio = (player.player_rating.rating_sigma**2) / (team_sigma_difference**2)
        player_mu_deltas[player.player_id] += (
            mu_direction * (player.player_rating.rating_sigma**2 / team_sigma_difference)
        ) * team_i_mean_correction
        player_sigma_deltas[player.player_id] *= math.sqrt(1 - variance_ratio * team_i_variance_correction)

    def _update_player_rating(
        self,
        player: PlayerObject,
        player_mu_deltas: dict[int, float],
        player_sigma_deltas: dict[int, float],
    ) -> PlayerObject:
        """Update the player rating based on the deltas."""
        return PlayerObject(
            player_id=player.player_id,
            player_rating=RatingObject(
                rating_mu=player.player_rating.rating_mu + player_mu_deltas[player.player_id],
                rating_sigma=player.player_rating.rating_sigma * player_sigma_deltas[player.player_id],
            ),
        )
