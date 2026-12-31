"""What the page asks for. The same code answers on Cloudflare and on your computer."""

from backtest import backtest
from hindsight import with_hindsight
from prices import KINDS, make_prices
from rules import RULES, hold

COSTS = {"0": 0.0, "0.1": 0.001, "0.5": 0.005}  # percent of each trade
MARKETS = [str(number) for number in range(1, 51)]  # of each kind


def simulate(query):
    """Only fixed choices, because the demo is public. Anything else raises a ValueError."""
    kind, number, rule, cost = (query.get(name, "") for name in ("kind", "number", "rule", "cost"))
    if kind not in KINDS or number not in MARKETS or rule not in RULES or cost not in COSTS:
        raise ValueError("Unknown choice")

    market = make_prices(kind, number)
    peeking = with_hindsight(RULES[rule])(market)
    return {
        "prices": [round(day.close, 2) for day in market],
        "rule": describe(backtest(market, RULES[rule], COSTS[cost])),
        "hold": describe(backtest(market, hold, COSTS[cost])),
        "hindsight": describe(backtest(market, peeking, COSTS[cost])),
    }


def describe(result):
    return {
        "worth": [round(value, 2) for value in result.worth],
        "trades": result.trades,
        "fees": round(result.fees, 2),
    }
