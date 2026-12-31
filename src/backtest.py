"""The simulator: it walks through the days one by one and never looks ahead."""

from collections import namedtuple

Result = namedtuple("Result", "worth trades fees decisions")


def backtest(market, rule, cost=0.001, start=1000.0):
    """Follow `rule` day by day. `cost` is the part of each trade lost in fees, 0.001 is 0.1%."""
    closes = [day.close for day in market]
    cash, shares, fees = start, 0.0, 0.0
    worth, trades, decisions = [], [], []
    own = False  # what the rule decided last evening

    for today, day in enumerate(market):
        # Morning: carry out last evening's decision, at the price the day opens with.
        if own and shares == 0:
            fees += cash * cost
            shares, cash = cash * (1 - cost) / day.open, 0.0
            trades.append((today, "buy"))
        elif not own and shares > 0:
            fees += shares * day.open * cost
            cash, shares = shares * day.open * (1 - cost), 0.0
            trades.append((today, "sell"))

        # Evening: the day is over. Only now does the rule see its closing price.
        worth.append(cash + shares * day.close)
        own = rule(closes[: today + 1])
        decisions.append(own)

    return Result(worth, trades, fees, decisions)
