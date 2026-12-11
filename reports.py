
# Determine the color level for a TABE score

PASSING_SCORE = 535
CLOSE_SCORE = 500


def get_score_color(score):
    if score >= PASSING_SCORE:
        return "green"
    elif score >= CLOSE_SCORE:
        return "yellow"
    else:
        return "red"
