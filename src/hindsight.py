"""The mistake this project is about, and the check that catches it."""

from backtest import backtest
from prices import Day


def with_hindsight(rule):
    """The mistake: a rule that also sees the closing price of the day it is about to trade.

    It is one day of the future, and an easy slip to make with a table of prices at hand.
    """

    def prepare(market):
        closes = [day.close for day in market]
        return lambda past: rule(closes[: len(past) + 1])

    return prepare


def uses_the_future(prepare, market):
    """Change the future and run again. If a decision from before the change is different, the
    rule has seen what it should not.

    `prepare(market)` builds the rule from the whole market, so it has every chance to peek.
    """
    before = backtest(market, prepare(market)).decisions
    for cut in range(50, len(market), 50):
        for factor in (0.01, 100):  # a crash and a boom that no rule could miss
            changed = market[:cut] + [Day(day.open * factor, day.close * factor) for day in market[cut:]]
            after = backtest(changed, prepare(changed)).decisions
            if after[:cut] != before[:cut]:
                return True
    return False
