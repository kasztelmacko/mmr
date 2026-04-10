from abc import abstractmethod

from mmr.core.models import TeamInMatchObject, TeamObject


class SkillEvaluationInterface:
    """Abstract base class for skill evaluation interfaces."""

    @abstractmethod
    def calculate_match_quality(self, teams: list[TeamObject]) -> float:
        pass

    @abstractmethod
    def update_ratings(self, teams_in_match: list[TeamInMatchObject]) -> list[TeamObject]:
        pass
