"""The money, checked against sums done by hand."""

import pytest

from backtest import backtest
from prices import Day, make_prices
from rules import RULES, hold

MARKET = [Day(10, 10), Day(20, 25), Day(50, 40), Day(30, 60)]


def plan(*decisions):
    """A rule that ignores prices and follows a list."""
    return lambda past: decisions[len(past) - 1]


def test_a_decision_is_carried_out_the_next_morning():
    result = backtest(MARKET, plan(True, False, False, False), cost=0)
    # Decided on day 0, bought at the opening price of day 1 (20): 1000 / 20 = 50 shares.
    # Decided on day 1, sold at the opening price of day 2 (50): 50 * 50 = 2500.
    assert result.trades == [(1, "buy"), (2, "sell")]
    assert result.worth == [1000, 50 * 25, 2500, 2500]


def test_every_trade_pays_its_cost():
    result = backtest(MARKET, plan(True, False, False, False), cost=0.01)
    # Buying: 1000 loses 10, and 990 buys 49.5 shares. Selling: 49.5 * 50 = 2475 loses 24.75.
    assert result.worth[-1] == pytest.approx(2450.25)
    assert result.fees == pytest.approx(34.75)


def test_deciding_on_the_last_evening_changes_nothing():
    assert backtest(MARKET, plan(False, False, False, True)).trades == []


def test_a_higher_cost_never_ends_with_more():
    market = make_prices("sideways", 7)
    for rule in RULES.values():
        ends = [backtest(market, rule, cost).worth[-1] for cost in (0, 0.001, 0.005)]
        assert ends == sorted(ends, reverse=True)


def test_holding_moves_with_the_price():
    market = make_prices("climbing", 3)
    result = backtest(market, hold, cost=0)
    assert result.worth[-1] == pytest.approx(1000 * market[-1].close / market[1].open)
    assert result.trades == [(1, "buy")]
