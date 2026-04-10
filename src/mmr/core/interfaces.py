from mmr.core.models import TeamObject, PlayerObject, RatingObject

class SkillEvaluationInterface:
    def evaluate_match_quality(self, teams: list[TeamObject]) -> float:
        pass

    def evaluate_new_player_rating(self, player: PlayerObject) -> RatingObject:
        pass