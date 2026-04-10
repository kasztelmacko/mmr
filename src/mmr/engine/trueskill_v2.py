import math

from mmr.core.interfaces import SkillEvaluationInterface
from mmr.core.models import PlayerObject, RatingObject, TeamInMatchObject
from mmr.utils.math_helpers import calculate_mean_correction, calculate_variance_correction


class TrueSkillV2(SkillEvaluationInterface):
    BETA = 0.03
    DRAW_MARGIN = 0

    def update_ratings(self, teams_in_match: list[TeamInMatchObject]) -> list[PlayerObject]:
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
        player_mu_deltas = {player.player_id: 0.0 for team in teams_in_match for player in team.team_players}
        player_sigma_deltas = {player.player_id: 1.0 for team in teams_in_match for player in team.team_players}
        return player_mu_deltas, player_sigma_deltas

    def _calculate_player_deltas(
        self,
        teams_in_match_sorted: list[TeamInMatchObject],
        player_mu_deltas: dict[int, float],
        player_sigma_deltas: dict[int, float],
    ) -> None:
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
        return math.sqrt(team_i.team_rating.rating_sigma**2 + team_j.team_rating.rating_sigma**2 + (2 * self.BETA**2))

    def _calculate_team_corrections(
        self, team_i: TeamInMatchObject, team_j: TeamInMatchObject, team_sigma_difference: float
    ) -> tuple[float, float]:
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
        return PlayerObject(
            player_id=player.player_id,
            player_rating=RatingObject(
                rating_mu=player.player_rating.rating_mu + player_mu_deltas[player.player_id],
                rating_sigma=player.player_rating.rating_sigma * player_sigma_deltas[player.player_id],
            ),
        )
