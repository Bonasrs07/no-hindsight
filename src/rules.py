"""The trading rules. A rule looks at the closing prices so far and says: own it, or not."""


def follow(past):
    """Own it on the day after a rise."""
    return len(past) > 1 and past[-1] > past[-2]


def trend(past):
    """Own it while the last 20 days are, on average, above the last 60."""
    if len(past) < 60:
        return False
    return sum(past[-20:]) / 20 > sum(past[-60:]) / 60


def highs(past):
    """Own it while the highest price of the last 40 days is more recent than the lowest."""
    if len(past) < 40:
        return False
    recent = past[-40:]
    return recent.index(max(recent)) > recent.index(min(recent))


def hold(past):
    """Buy on the first day and never sell. This is what the others have to beat."""
    return True


RULES = {"follow": follow, "trend": trend, "highs": highs}
