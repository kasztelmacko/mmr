import math

from pydantic import BaseModel, computed_field


class RatingObject(BaseModel):
    rating_mu: float
    rating_sigma: float


class PlayerObject(BaseModel):
    player_id: int
    player_rating: RatingObject


class TeamObject(BaseModel):
    team_players: list[PlayerObject]

    @computed_field
    @property
    def team_rating(self) -> RatingObject:
        """
        Dynamically calculates team mu and sigma^2.
        Sigma_team = sqrt(sum of sigmas squared)
        """
        total_mu = sum(p.player_rating.rating_mu for p in self.team_players)
        total_sigma_sq = sum(p.player_rating.rating_sigma**2 for p in self.team_players)

        return RatingObject(rating_mu=total_mu, rating_sigma=math.sqrt(total_sigma_sq))


class TeamInMatchObject(TeamObject):
    team_match_position: int
