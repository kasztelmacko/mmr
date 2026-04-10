"""
BETA: Parameter indicating how much a player's performance in a single match can vary from their true skill.
    It represents the standard deviation of the player's performance distribution.
DRAW_MARGIN: Parameter used to indicate if the distance between teams ratings within which the match outcome
    is considered a draw. It defines the margin of error of skill equality. The larger the margin, the more
    likely the system assumes a draw should occur between two teams. If the margin is 0, the system assumes
    that the draw is impossible.
"""

BETA = 0.03
DRAW_MARGIN = 0
