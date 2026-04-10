from pydantic import BaseModel


class RatingObject(BaseModel):
    rating_mu: float
    rating_sigma: float


class PlayerObject(BaseModel):
    player_id: int
    player_mmr: int
    player_rating: RatingObject


class TeamObject(BaseModel):
    team_rating: RatingObject
    team_players: list[PlayerObject]
