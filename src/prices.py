"""Invented prices. Nothing here comes from a real market.

They have no memory: yesterday says nothing about tomorrow. So no rule can be truly good here.
One that looks brilliant was lucky, or it has seen the future.
"""

import random
from collections import namedtuple

Day = namedtuple("Day", "open close")

# How each kind of market behaves: the usual move in a day, and how much it swings.
KINDS = {
    "climbing": (0.0008, 0.011),
    "falling": (-0.0008, 0.013),
    "sideways": (0.0, 0.010),
    "stormy": (0.0002, 0.024),
}


def make_prices(kind, number, days=500):
    """The same kind and number always give the same prices, so a result can be repeated."""
    usual, swing = KINDS[kind]
    dice = random.Random(f"{kind}-{number}")
    price, market = 100.0, []
    for _ in range(days):
        opening = price * (1 + dice.gauss(0, swing / 3))  # the price also moves at night
        price = opening * (1 + usual + dice.gauss(0, swing))
        market.append(Day(opening, price))
    return market
