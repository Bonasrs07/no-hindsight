"""The promise of this project: a decision can only depend on the past."""

import pytest

from backtest import backtest
from hindsight import uses_the_future, with_hindsight
from prices import KINDS, make_prices
from rules import RULES

MARKETS = [make_prices(kind, number) for kind in KINDS for number in (1, 2)]


@pytest.mark.parametrize("name", RULES)
def test_changing_the_future_never_changes_the_past(name):
    for market in MARKETS:
        assert not uses_the_future(lambda _: RULES[name], market)


@pytest.mark.parametrize("name", RULES)
def test_the_check_catches_a_rule_that_sees_one_day_ahead(name):
    for market in MARKETS:
        assert uses_the_future(with_hindsight(RULES[name]), market)


def test_each_evening_the_rule_gets_the_days_so_far_and_nothing_else():
    market = make_prices("stormy", 1, days=30)
    seen = []
    backtest(market, lambda past: seen.append(past) or False)
    for today, past in enumerate(seen):
        assert past == [day.close for day in market[: today + 1]]


def test_a_rule_cannot_change_the_prices():
    market = make_prices("climbing", 1, days=30)

    def vandal(past):
        past.clear()
        return True

    assert backtest(market, vandal).worth == backtest(market, lambda past: True).worth


def test_one_day_of_hindsight_turns_a_losing_rule_into_a_fortune():
    follow = RULES["follow"]
    for market in MARKETS:
        honest = backtest(market, follow).worth[-1]
        peeking = backtest(market, with_hindsight(follow)(market)).worth[-1]
        assert peeking > 3 * honest
