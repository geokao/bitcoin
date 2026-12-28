# Bitcoin Price Forecaster weekly scorecard

The free [Bitcoin Price Forecaster](https://geokao.github.io/bitcoin/) makes a forecast every week for 3 months, 6 months, and 1 year ahead, shared on X at [@BTCForecastApp](https://x.com/BTCForecastApp). This log keeps each weekly forecast exactly as it was published, including the 1-month forecast, and checks it later against the price that actually arrived.

The forecasts are computed with the live page's own code, [`docs/forecaster.js`](../docs/forecaster.js) and [`docs/params.json`](../docs/params.json), from the live Bitcoin price. This log is separate from [`method/forecast-log.csv`](../method/forecast-log.csv).

## Latest forecast: week 1, December 28, 2026

Bitcoin price when the forecast was made: **$48,502** (Coinbase spot, 19:20 UTC).

| Ahead | Target date (UTC) | Forecast | Range | Range label | Growth from today's price |
| --- | --- | --- | --- | --- | --- |
| 3 months | March 28, 2027 | $48,502 | $35,785 to $79,084 | 80% range | 0% |
| 6 months | June 26, 2027 | $81,946 | $52,699 to $112,304 | Likely range | +69.0% |
| 1 year | December 28, 2027 | $131,795 | $83,378 to $187,050 | 80% range | CAGR +171.9% |

Growth follows the live page: at 1 year it is the yearly growth rate (CAGR); at 3 and 6 months it is the plain change from today's price. The 1-month forecast is kept in [scorecard.csv](scorecard.csv) so the 1-month track record can be graded too.

## Track record so far

| Ahead | Forecasts checked | Inside the range | Below the range | Above the range | Next check (UTC) |
| --- | --- | --- | --- | --- | --- |
| 1 month | 0 | none yet | none yet | none yet | January 27, 2027 |
| 3 months | 0 | none yet | none yet | none yet | March 28, 2027 |
| 6 months | 0 | none yet | none yet | none yet | June 26, 2027 |
| 1 year | 0 | none yet | none yet | none yet | December 28, 2027 |

## Every weekly forecast

| Week | Date (UTC) | Bitcoin | 3 months: forecast (range) | 6 months: forecast (range) | 1 year: forecast (range) | X post | Commit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-28 | $48,502 | $48,502 ($35,785 to $79,084) | $81,946 ($52,699 to $112,304) | $131,795 ($83,378 to $187,050) | not posted yet | [`78a5997`](https://github.com/geokao/bitcoin/commit/78a5997869ff3118cbf5097df7a239e1df288055) |

### Checks

| Week | 1 month: actual | Inside | 3 months: actual | Inside | 6 months: actual | Inside | 1 year: actual | Inside |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | due 2027-01-27 |  | due 2027-03-28 |  | due 2027-06-26 |  | due 2027-12-28 |  |

The 1-month forecast and range for every week are in [scorecard.csv](scorecard.csv).

## How a forecast is checked

- Each weekly row is checked at four target dates: 30, 90, 180, and 365 days after its snapshot date.
- The actual price is the Coin Metrics daily close (PriceUSD, UTC) on the target date, the same source the Forecaster uses.
- A forecast is inside when the logged low is less than or equal to the actual price, and the actual price is less than or equal to the logged high.
- The score for each length is the number of checked forecasts whose actual price landed inside the range.
- Misses are reported too, as below the range or above it.
- "Inside" means inside the range logged that week. The page calls the 3-month and 1-year ranges "80% range". It calls the 6-month range "Likely range", because that range held in 86% of its past tests. The label columns record the page's wording.
- Weekly forecasts overlap, especially at 6 months and 1 year, so the number checked counts forecasts, not separate stretches of market history.
- A logged forecast is never edited. If the method changes later, earlier rows keep the numbers and method they were logged with.

## How to verify

1. Open the [commit history of scorecard.csv](https://github.com/geokao/bitcoin/commits/main/scorecard/scorecard.csv). Each row first appears in one commit, and that commit's hash and time are its permanent timestamp.
2. Compare later versions of the file with that first commit. The forecast columns of an earlier row never change.
3. Recompute a week with [`update_scorecard.py`](update_scorecard.py) and the live page code, using the price, time, and settings recorded in that row.
4. Check each actual price against the Coin Metrics daily close on the target date.

## Disclaimer

This is a learning tool and a public record of its forecasts, not financial advice.
