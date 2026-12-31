# No Hindsight

**Demo with invented prices:** a trading simulator in Python that hides the future from the strategy, and a test that proves it.

**[Open the live demo](https://no-hindsight.pages.dev)**

![No Hindsight: a price chart whose last days are covered by a black sheet](docs/screenshot.png)

It is easy to build a simulator that lies. If a strategy sees even one day of the future, by accident, it looks brilliant and fails with real money. This project runs simple strategies on invented prices, with costs, and shows next to each one what the same strategy would seem to earn with that mistake.

This is not investment advice and it promises no profit. There is no real market data, no broker and no way to place an order.

## Run it

You need [Python](https://python.org) 3.12 or newer. Nothing to install, no account and no keys.

```sh
python3 serve.py
```

Then open http://localhost:8787.

## How it works

```mermaid
flowchart LR
  M["prices.py: invented market"] --> B["backtest.py: day by day"]
  R["rules.py: the strategies"] <-->|"past prices only"| B
  B --> A[api.py] --> P[The page]
  H["hindsight.py: the mistake, and the check that catches it"] --> B
```

| Part | File |
| --- | --- |
| The simulator | `src/backtest.py` |
| The strategies | `src/rules.py` |
| The invented prices | `src/prices.py` |
| The mistake, and the check | `src/hindsight.py` |
| The answers for the page | `src/api.py` |
| The page | `site/public/` |

**Stack:** Python with no libraries, Cloudflare Workers and Pages, plain JavaScript and SVG.

This demo runs on Cloudflare. For production apps I use Supabase and Vercel.

## What one day of hindsight is worth

200 invented markets, 500 days each, 0.1% cost for each trade. Make the table again with `python3 compare.py`.

| Strategy | $1,000 became, on average | Beat just holding |
| --- | --- | --- |
| Just holding | $1,085 | |
| Own it the day after a rise | $816 | 18% |
| The same, with hindsight | $25,245 | 100% |
| 20 day average above the 60 day one | $1,041 | 44% |
| The same, with hindsight | $1,074 | 48% |
| Last 40 day high newer than the low | $1,051 | 48% |
| The same, with hindsight | $1,164 | 62% |

The first mistake is easy to see. The second is worse, because $1,074 looks normal. That is why there is a test.

## Three decisions

**1. The strategy never holds the full list.** Each evening the simulator calls the rule with a copy of the closing prices up to that day, `closes[: today + 1]`. The rule cannot look ahead by accident, because the future is not in what it gets. It decides after the close, and the order goes through at the next morning's opening price, not at a price it has already seen.

**2. Change the future and see if the past moves.** A rule could still get the prices some other way. So `uses_the_future` runs the simulation, changes every price after a certain day, and runs it again. If any decision from before that day is different, the rule has seen the future. The test runs it on the honest rules, which pass, and on the same rules with the mistake, which it must catch.

**3. Prices with no memory.** The invented market is random: yesterday says nothing about tomorrow. So I know the right answer in advance. No rule can be truly good here. One that looks brilliant over 200 markets is a bug in my simulator. With real prices I could not tell a good strategy from a mistake.

## Tests

```sh
uv run pytest   # or: pip install pytest && pytest
```

- **The future** (`tests/test_hindsight.py`): the check passes honest rules and catches the ones that see one day ahead.
- **The money** (`tests/test_backtest.py`): purchases, sales and costs against sums done by hand.
- **The prices** (`tests/test_prices.py`): they can be made again, and they have no memory.
- **The demo** (`tests/test_api.py`, `tests/test_page.py`): only the offered choices are accepted, and the numbers in this README are the ones the simulator gives.

## Put it on Cloudflare

Everything used here exists on the free plan. You need [uv](https://docs.astral.sh/uv/) and [Node.js](https://nodejs.org) 22.

```sh
npx wrangler login
npx wrangler pages project create no-hindsight --production-branch main
uv run --group cloud pywrangler deploy
cd site && npx wrangler pages deploy --branch main
```

The Python Worker has no public address of its own. Cloudflare Pages serves the page and passes `/api` on to it.

## Left out

- **Real prices and orders.** This project is about whether a simulation can be trusted, not about trading.
- **Buying with borrowed money, or betting on a fall.** Everything is either in cash or in the one invented share.
- **Costs that change.** A real order also moves the price a little. Here each trade costs a fixed part.

Built by me with AI coding agents.
