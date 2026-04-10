from mmr.core.models import PlayerObject, RatingObject, TeamObject


class SkillEvaluationInterface:
    def evaluate_match_quality(self, teams: list[TeamObject]) -> float:
        pass

    def evaluate_new_player_rating(self, player: PlayerObject) -> RatingObject:
        pass
