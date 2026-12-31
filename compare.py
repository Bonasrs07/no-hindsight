"""Runs every rule over 200 invented markets: python3 compare.py"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from backtest import backtest
from hindsight import with_hindsight
from prices import KINDS, make_prices
from rules import RULES, hold

COST = 0.001


def compare():
    """For each way to trade: its name, the average end of $1,000, and how often it beat holding."""
    markets = [make_prices(kind, number) for kind in KINDS for number in range(1, 51)]
    holding = [backtest(market, hold, COST).worth[-1] for market in markets]

    def judge(name, prepare):
        ends = [backtest(market, prepare(market), COST).worth[-1] for market in markets]
        wins = sum(end > held for end, held in zip(ends, holding))
        return name, f"${sum(ends) / len(ends):,.0f}", f"{wins / len(ends):.0%}"

    rows = [judge("just holding", lambda market: hold)]
    for name, rule in RULES.items():
        rows.append(judge(name, lambda market: rule))
        rows.append(judge(f"{name}, with hindsight", with_hindsight(rule)))
    return rows


if __name__ == "__main__":
    print(f"{'':25}{'$1,000 became':>15}{'beat holding':>15}")
    for name, end, wins in compare():
        print(f"{name:25}{end:>15}{wins:>15}")
