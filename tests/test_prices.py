from prices import KINDS, make_prices


def test_the_same_market_can_be_made_again():
    assert make_prices("stormy", 4) == make_prices("stormy", 4)
    assert make_prices("stormy", 4) != make_prices("stormy", 5)


def test_prices_have_no_memory():
    """After a rise, tomorrow rises as often as after a fall. No rule can use what is not there."""
    after = {True: [], False: []}
    for kind in KINDS:
        for number in range(1, 51):
            closes = [day.close for day in make_prices(kind, number)]
            rises = [today > before for before, today in zip(closes, closes[1:])]
            for yesterday, today in zip(rises, rises[1:]):
                after[yesterday].append(today)
    chance = {key: sum(values) / len(values) for key, values in after.items()}
    assert abs(chance[True] - chance[False]) < 0.02
