from mmr.core.models import PlayerObject, RatingObject, TeamInMatchObject
from mmr.engine.trueskill_v2 import TrueSkillV2

engine = TrueSkillV2()

team_1 = TeamInMatchObject(
    team_match_position=1,
    team_players=[
        PlayerObject(
            player_id=1,
            player_rating=RatingObject(rating_mu=30.0, rating_sigma=6),
        )
    ],
)

team_2 = TeamInMatchObject(
    team_match_position=2,
    team_players=[
        PlayerObject(
            player_id=2,
            player_rating=RatingObject(rating_mu=25.0, rating_sigma=8.333),
        )
    ],
)
updated_players = engine.update_ratings([team_1, team_2])
