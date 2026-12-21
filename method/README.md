# How the live forecaster's choices were tested

The page in `../docs/` forecasts the bitcoin price 1 day, 1 week, 1 month, 3 months, 6 months, 1 year, 5 years and 10 years ahead.
For each length of time it uses the method chosen by rules fixed before the tests ran, and it prints how often that method's range held.
At 1 day, 1 month and 3 months no method beat simply assuming today's price by enough to pass those rules; there, the useful part
is the range. This folder holds the tests, the two specifications they implement, the code that turns their results into
`../docs/params.json`, and the twin test showing the page computes exactly what the tests computed. All of it is CC0, like the rest of
this repository. The data is not: see Data below.

## Reproduce it

Needs Python 3.9+ with numpy and scipy, and Node 18+ for the last step.

```
cd method
python3 get_data.py --end 2026-12-19      # Coin Metrics community data, 2009-01-03 .. 2026-12-19, into data/; prints its sha256
python3 test_nearterm.py                  # 1 day .. 3 months, about 15 s; writes data/params-nearterm.json, data/nearterm/results.json
python3 test_horizons.py                  # 6 months .. 10 years, about 10 s; writes data/params-horizons.json, data/horizons/results.json
python3 build_params.py --out /tmp/params.json
cmp /tmp/params.json ../docs/params.json && echo "identical to the page's settings"
node twin_test.mjs                        # the page's maths (docs/forecaster.js) = live_reference.py, to 1e-9 and to the dollar
```

Downloaded on 2026-12-20, `get_data.py --end 2026-12-19` wrote `coinmetrics-btc-2026-12-19.json` with sha256
`56c4341b3c6adbd82cc6f512fa24ef920a81fb7a84961dce24e99c1d2d3ff609`.
A different checksum means Coin Metrics has revised its history since then; the tests will stop at their check of the
2026-12-19 close or give slightly different numbers.

Both test scripts are frozen to data through 2026-12-19 and assert that day's close ($47,070). Every forecast at a test date uses
only data up to that date. A few checks in the original runs compared against private stored files (earlier backtest errors, a
forecast log); those print `SKIPPED` here. The checks that need nothing private still run: look-ahead (forecasts made from data
truncated at five dates must equal the full-data ones) with an injected leak that must fail, the scorer check (a swapped range must
score worse), and in `twin_test.mjs` planted price changes that must fail.

## Data

Daily price, block count and MVRV from [Coin Metrics Community Network Data](https://coinmetrics.io/community-network-data/),
licensed CC BY-NC 4.0. No data file is committed here; `get_data.py` downloads your own copy into `data/` (ignored by git), and the
test outputs land there too. The page fetches the same data live in the browser. `../docs/params.json` and the result tables below
are numbers derived from that CC BY-NC data (test scores, range settings and trend gaps), not the data itself.

## What was tested

The rules were written down before any result: `PREREG-nearterm-2026-12-20.md` and `PREREG-horizons-2026-12-20.md` (copies with
people's names, AI tool names and private file references removed). Additions made after the first results are labelled post-hoc
in the specs, in the scripts' output and in the tables below.

**1 day to 3 months** (`test_nearterm.py`). Weekly test dates from 2016-07-10, scored again from 2019-01-06 and 2022-01-02, plus a
"recent record" of every daily test date from 2026-10-01 whose outcome is known (the recent record never picks anything). Each model
gives a middle forecast and an 80% range:

- RW-VOL (N0): today's price; range = today's price moved by σ·√h times the 10th and 90th percentiles of past standardized moves
  (σ = EWMA jumpiness of daily log10 returns, λ = 0.94; past moves from 2011-01-01 with an outcome known at the test date).
- RW-PLAIN (N3): today's price; range from all past moves over the same number of days.
- ENS-VOL (N4): average of the trend pull and the damped cycle echo (definitions below); jumpiness-sized range from its own past misses.
- PULL-VOL (N6): the trend pull; jumpiness-sized range from its own past misses.
- CYCLE REPEAT (N1): replay of the price path over the last 210,000 blocks; range from its own past misses.
- FIXED BAND (N2): the ENS-VOL middle with a fixed range taken from an earlier full-history backtest (it saw outcomes after each
  test date, so it is flattered; its three numbers are written into `test_nearterm.py`).

Score: the 80% interval score in log10, (U − L) + 10·[(L − y)⁺ + (y − U)⁺]; lower is better. RW-VOL is used unless a challenger
(N3, N4, N6) has a lower mean score since 2016 with a 90% moving-block bootstrap interval of the difference entirely above zero
(2,000 draws, 13-week blocks, 26 at 3 months). A range counts as calibrated when it held in 75–85% of tests. Post-hoc additions,
labelled as such: a walk-forward version of the fixed band (N2-WF; it could only replace the chosen model with a better score,
an interval below zero and 75–85% coverage; it replaced nothing), RW-VOL with moves pooled from 2016 (N0-P16; reported, never
picks) and the 1-day length. Only PULL-VOL at 1 week passed the rule; at 1 day, 1 month and 3 months some challengers had a lower
mean score, but not by enough to pass it, so RW-VOL stays.

**6 months to 10 years** (`test_horizons.py`). Weekly test dates from 2013-01-06; the method is picked on the tests since 2016-07-10
(since 2013-01-06 for 7 and 10 years, where too few later outcomes exist). Nine candidates: price stays put, Cycle Repeat, and three
trend methods each on two clocks, plus a cautious line:

- C-LINE: the calendar trend, log10 price = a + n·log10(days since 2009-01-03), least squares on data up to the test date, read at the target date.
- C-PULL: C-LINE plus today's gap to it times ρ_h = Σ e_i·e_{i+h} / Σ e_i² over past gaps e (needs at least 365 past pairs at lag h).
- C-ENS: average of C-PULL and the damped echo (the last 210,000 blocks replayed, scaled by the ratio of recent to earlier cycle size, kept within 0.25–1).
- C-K75: the calendar trend growing at 75% of its pace.
- B-LINE, B-PULL, B-ENS: the same three on the block clock: time counted in bitcoin blocks (log10 of the running block count),
  with the future block count = today's + 144 per day.

Winner = lowest median |log10 error| on the picking period; methods within 0.004 of the best count as tied and the simplest wins
(price stays put < line < cautious line < pull < average). A method must be defined on every finished test date of that period.
One consequence, at 5 years: B-PULL scored ×1.31 against the winner's ×1.40 on 284 of the 285 test dates, but it is undefined on
the first one (2016-07-10: fewer than 365 past pairs), so the rule left it out. That is reported on the page and below, and decides
nothing. Range = the 10th to 90th percentiles of the winner's errors there. "Range held" = walk-forward coverage: at each test date
with at least 30 earlier finished errors, does the outcome fall in the range built from those earlier errors? At 5 and 10 years no
test date has 30 earlier finished errors, so coverage cannot be measured yet.

## How the page uses the results (`build_params.py`)

- "80% range" only where the measured share of tests the range held is 75–85%; otherwise "Likely range" with the measured share,
  and the page says why it is not called an 80% range. At 5 and 10 years it says there are too few past outcomes to measure it.
- 1 day, 1 month and 3 months: the line "No method beat simply assuming today's price by enough to pass the rule fixed before the
  tests; the useful part here is the range."
- Scorecard, 1 day to 3 months: on the weekly tests since 2016 (the ones the pick used), the range score (mean interval score),
  the share of tests the range held and the typical miss (10^median |log10 error| of the middle), for the method shown, the other
  three candidates and Cycle Repeat. 6 months to 10 years: per test period with at least 52 test dates, the typical miss of the
  method shown, the runner-up (5 and 10 years), Cycle Repeat (where it is defined) and "price stays put"; at 5 years, the B-PULL note.
- Trend gap. For a method built on a trend (PULL-VOL: calendar; B-ENS, B-LINE: block clock), `build_params.py` stores the lowest and
  highest gap to that trend (log10 price minus the trend fitted on data up to that day) over the test dates of the period the method
  was picked on. The page computes today's gap live; outside that span it says "This method has never been tested from here." On
  the 2026-12-19 close the block-clock gap is −0.441 (price about 0.36 times the trend), below the lowest tested gap at 6 months and
  1 year (−0.369, 2023-01-01) and at 5 years (−0.296), so the note shows there. The 10-year tests (since 2013) reached −0.543
  (2015-08-30) and the 1-week calendar gap at a test date reached −0.503 (2026-12-06), so on that close there is no note at those
  two lengths; the page re-checks with the live price.
- A note where the method's forecast was above the real price in more than 70% of the tests it was picked on (10 years: 81%),
  and where those tests span fewer than 3 separate stretches of that length (5 and 10 years).
- Recent record: 1 day to 1 month, every daily test date since 2026-10-01 whose outcome is known; 6 months and 1 year, the last 12
  finished weekly tests, each against the range built only from the errors finished before it, with how many ran high.
- 6 months and 1 year (B-ENS): a note that part of the method replays the last four years, so the forecast can shift a little
  from one day to the next. The page does not smooth this, so it stays the method that was tested.
- The box at the top (added after the results): at 1 year, the typical miss of the method shown (B-ENS, ×1.36) against the three
  published models tested the same way on the same 493 weekly tests since 2016: the power law on calendar time (C-LINE, ×1.59), the
  power law on block time (B-LINE, ×1.51) and Cycle Repeat (×1.80). `build_params.py` stops if the method shown does not beat all
  three. The count of successful challenges is kept by hand in `build_params.py` (`CHALLENGES`); a challenge succeeds only if a
  free, public model beats this one in the same weekly tests.
- Growth: 1 year and longer, the yearly growth from today's price to the forecast's middle and range ends,
  (target ÷ today's price)^(365.25 ÷ days) − 1; shorter lengths show the plain change. The growth calculator on the page applies the
  same formula to a price paid and a start date the reader enters; those numbers stay in the browser (no storage, no requests).

## The today rule (page and `live_reference.py`)

1. History = complete UTC days; a trailing row with no block count (the unfinished day) is dropped.
2. The live price stands in for today's close, at today's UTC date, with the live block height (mempool.space; if that fails, the
   last height + 144 per day).
3. If the history is 2 or 3 days late, the days in between carry the last close forward and the new blocks are split evenly:
   day j of g gets int(B·j/g) − int(B·(j−1)/g).
4. If the price history does not load, or ends more than 3 days ago, the page shows "Price history unavailable right now" and no
   forecast. If the live price fails, the forecast starts from the last daily close only when that close is yesterday's; otherwise
   no forecast is shown.
5. Jumpiness σ uses complete days only. The page reloads the price history every hour.

## Files

- `get_data.py` downloads the data. `core.py` data loading, calendar trend, pull, echo, Cycle Repeat.
  `test_planc_trend.py` block-clock functions (an earlier trend test; its own main run is not needed here).
- `PREREG-nearterm-2026-12-20.md`, `PREREG-horizons-2026-12-20.md` the specifications, written before any result.
- `test_nearterm.py`, `test_horizons.py` the two tests. `build_params.py` results → `../docs/params.json`, and the tables below.
- `live_reference.py` the page's maths in Python (with the today rule). `twin_test.mjs` page = Python, to the dollar.

## Results

<!-- tables:start -->
Generated by `build_params.py --tables` from `data/nearterm/results.json` and `data/horizons/results.json` (data through 2026-12-19, last close $47,070).

### 1 day to 3 months: what the page uses

| length | method | range held (weekly tests since 2016-07-10) | label | recent record (daily tests since 2026-10-01) | from the last close |
|---|---|---|---|---|---|
| 1 day | RW_VOL | 73.4% of 545 | Likely range | 77.2% of 79 (missed below 15, above 3) | $47,070 ($45,018 – $49,485) on 2026-12-20 |
| 1 week | PULL_VOL | 82.7% of 544 | 80% range | 71.2% of 73 (missed below 21, above 0) | $48,195 ($41,203 – $55,729) on 2026-12-26 |
| 1 month | RW_VOL | 79.9% of 541 | 80% range | 20.0% of 50 (missed below 40, above 0) | $47,070 ($35,245 – $80,501) on 2027-01-18 |
| 3 months | RW_VOL | 83.3% of 533 | 80% range | — (none finished yet) | $47,070 ($29,131 – $156,568) on 2027-03-19 |

**1 day: every model, weekly tests since 2016-07-10** (interval score: lower is better; it charges for width and 10× for a miss)

| model | tests | interval score | range held | typical range width | typical miss of the middle |
|---|---|---|---|---|---|
| RW-VOL: price stays put, range sized to recent jumpiness (EWMA) **(used)** | 545 | 0.0587 | 73.4% | ×1.064 | ×1.017 |
| RW-PLAIN: price stays put, range from all past same-length moves | 545 | 0.0611 | 81.1% | ×1.093 | ×1.017 |
| ENS-VOL: trend pull + cycle echo, jumpiness-sized range | 545 | 0.0670 | 78.0% | ×1.098 | ×1.021 |
| PULL-VOL: trend pull, jumpiness-sized range | 545 | 0.0586 | 72.8% | ×1.065 | ×1.017 |
| CYCLE REPEAT: replay of the last 210,000 blocks | 545 | 0.0933 | 83.3% | ×1.158 | ×1.031 |
| FIXED BAND: trend pull + cycle echo, fixed range from an earlier full-history backtest | 545 | 0.0674 | 78.0% | ×1.095 | ×1.021 |
| WALK-FORWARD BAND (post-hoc): trend pull + cycle echo, range from its own earlier misses | 545 | 0.0670 | 81.1% | ×1.107 | ×1.021 |
| RW-VOL with moves pooled from 2016 (post-hoc, never picks) | 544 | 0.0583 | 73.3% | ×1.066 | ×1.018 |

Post-hoc rows were added after the first results (labelled so in the test output); they could not change the pick unless they passed
their own stricter rule, and none did.

**1 week: every model, weekly tests since 2016-07-10** (interval score: lower is better; it charges for width and 10× for a miss)

| model | tests | interval score | range held | typical range width | typical miss of the middle |
|---|---|---|---|---|---|
| RW-VOL: price stays put, range sized to recent jumpiness (EWMA) | 544 | 0.1523 | 81.4% | ×1.235 | ×1.046 |
| RW-PLAIN: price stays put, range from all past same-length moves | 544 | 0.1571 | 88.2% | ×1.333 | ×1.046 |
| ENS-VOL: trend pull + cycle echo, jumpiness-sized range | 544 | 0.2047 | 87.1% | ×1.420 | ×1.060 |
| PULL-VOL: trend pull, jumpiness-sized range **(used)** | 544 | 0.1480 | 82.7% | ×1.234 | ×1.046 |
| CYCLE REPEAT: replay of the last 210,000 blocks | 544 | 0.2332 | 87.1% | ×1.536 | ×1.088 |
| FIXED BAND: trend pull + cycle echo, fixed range from an earlier full-history backtest | 544 | 0.1621 | 80.1% | ×1.273 | ×1.060 |
| WALK-FORWARD BAND (post-hoc): trend pull + cycle echo, range from its own earlier misses | 544 | 0.1643 | 86.4% | ×1.348 | ×1.060 |
| RW-VOL with moves pooled from 2016 (post-hoc, never picks) | 543 | 0.1528 | 78.6% | ×1.214 | ×1.046 |

Post-hoc rows were added after the first results (labelled so in the test output); they could not change the pick unless they passed
their own stricter rule, and none did.

**1 month: every model, weekly tests since 2016-07-10** (interval score: lower is better; it charges for width and 10× for a miss)

| model | tests | interval score | range held | typical range width | typical miss of the middle |
|---|---|---|---|---|---|
| RW-VOL: price stays put, range sized to recent jumpiness (EWMA) **(used)** | 541 | 0.3827 | 79.9% | ×1.787 | ×1.132 |
| RW-PLAIN: price stays put, range from all past same-length moves | 541 | 0.3602 | 90.0% | ×1.999 | ×1.132 |
| ENS-VOL: trend pull + cycle echo, jumpiness-sized range | 541 | 0.4131 | 88.5% | ×2.032 | ×1.147 |
| PULL-VOL: trend pull, jumpiness-sized range | 541 | 0.3802 | 86.1% | ×1.867 | ×1.126 |
| CYCLE REPEAT: replay of the last 210,000 blocks | 541 | 0.5652 | 92.2% | ×3.023 | ×1.222 |
| FIXED BAND: trend pull + cycle echo, fixed range from an earlier full-history backtest | 541 | 0.3384 | 77.4% | ×1.647 | ×1.147 |
| WALK-FORWARD BAND (post-hoc): trend pull + cycle echo, range from its own earlier misses | 541 | 0.3699 | 88.9% | ×2.003 | ×1.147 |
| RW-VOL with moves pooled from 2016 (post-hoc, never picks) | 536 | 0.3740 | 74.4% | ×1.651 | ×1.132 |

Post-hoc rows were added after the first results (labelled so in the test output); they could not change the pick unless they passed
their own stricter rule, and none did.

**3 months: every model, weekly tests since 2016-07-10** (interval score: lower is better; it charges for width and 10× for a miss)

| model | tests | interval score | range held | typical range width | typical miss of the middle |
|---|---|---|---|---|---|
| RW-VOL: price stays put, range sized to recent jumpiness (EWMA) **(used)** | 533 | 0.7717 | 83.3% | ×3.661 | ×1.289 |
| RW-PLAIN: price stays put, range from all past same-length moves | 533 | 0.7202 | 91.2% | ×4.249 | ×1.289 |
| ENS-VOL: trend pull + cycle echo, jumpiness-sized range | 533 | 0.7676 | 93.8% | ×4.178 | ×1.250 |
| PULL-VOL: trend pull, jumpiness-sized range | 533 | 0.8100 | 92.5% | ×4.529 | ×1.273 |
| CYCLE REPEAT: replay of the last 210,000 blocks | 533 | 1.0814 | 94.6% | ×9.478 | ×1.478 |
| FIXED BAND: trend pull + cycle echo, fixed range from an earlier full-history backtest | 533 | 0.5964 | 79.5% | ×2.374 | ×1.250 |
| WALK-FORWARD BAND (post-hoc): trend pull + cycle echo, range from its own earlier misses | 533 | 0.6839 | 88.2% | ×3.346 | ×1.250 |
| RW-VOL with moves pooled from 2016 (post-hoc, never picks) | 520 | 0.7784 | 72.7% | ×2.780 | ×1.291 |

Post-hoc rows were added after the first results (labelled so in the test output); they could not change the pick unless they passed
their own stricter rule, and none did.

### 6 months to 10 years: every length tested (the page shows 6 months, 1 year, 5 years, 10 years)

| length | chosen on (tests) | winner | typical miss | Cycle Repeat | price stays put | range held | forecast above outcome | separate stretches | from the last close |
|---|---|---|---|---|---|---|---|---|---|
| 6 months | since 2016-07-10 (520) | B-ENS | ×1.314 | ×1.621 | ×1.482 | 82.6% of 465 | 56% | 20.18 | $86,480 ($55,663 – $186,303) on 2027-06-17 |
| 1 year | since 2016-07-10 (493) | B-ENS | ×1.358 | ×1.802 | ×1.874 | 79.3% of 411 | 55% | 9.44 | $142,264 ($90,410 – $378,527) on 2027-12-19 |
| 2 years (not shown) | since 2016-07-10 (441) | B-PULL | ×1.378 | ×2.033 | ×2.419 | 47.6% of 307 | 54% | 4.22 | $329,817 ($212,075 – $719,943) on 2028-12-18 |
| 3 years (not shown) | since 2016-07-10 (389) | B-LINE | ×1.372 | ×2.218 | ×2.955 | 25.6% of 203 | 46% | 2.48 | $294,212 ($179,962 – $626,778) on 2029-12-18 |
| 5 years | since 2016-07-10 (285) | B-LINE | ×1.399 | — | ×7.340 | not measurable yet | 47% | 1.09 | $477,905 ($281,858 – $1,326,924) on 2031-12-19 |
| 7 years (not shown) | since 2013-01-06 (363) | B-LINE | ×1.424 | — | ×48.117 | not measurable yet | 53% | 0.99 | $746,273 ($409,037 – $1,368,403) on 2033-12-19 |
| 10 years | since 2013-01-06 (207) | B-LINE | ×1.488 | — | ×201.836 | not measurable yet | 81% | 0.39 | $1,368,554 ($422,064 – $1,619,006) on 2036-12-18 |

**6 months: every eligible method, weekly tests since 2016-07-10** (typical miss = 10^median |log10 error|; lower is better)

| method | tests | typical miss | forecast above outcome |
|---|---|---|---|
| B-ENS **(winner)** | 520 | ×1.314 | 56% |
| C-ENS | 520 | ×1.330 | 61% |
| B-PULL | 520 | ×1.388 | 51% |
| C-PULL | 520 | ×1.440 | 59% |
| NAIVE | 520 | ×1.482 | 38% |
| B-LINE | 520 | ×1.503 | 51% |
| C-K75 | 520 | ×1.536 | 57% |
| C-LINE | 520 | ×1.569 | 59% |
| CYCLE REPEAT | 520 | ×1.621 | 55% |

**1 year: every eligible method, weekly tests since 2016-07-10** (typical miss = 10^median |log10 error|; lower is better)

| method | tests | typical miss | forecast above outcome |
|---|---|---|---|
| B-ENS **(winner)** | 493 | ×1.358 | 55% |
| C-ENS | 493 | ×1.421 | 61% |
| B-LINE | 493 | ×1.513 | 49% |
| B-PULL | 493 | ×1.514 | 50% |
| C-K75 | 493 | ×1.577 | 53% |
| C-LINE | 493 | ×1.594 | 59% |
| C-PULL | 493 | ×1.624 | 60% |
| CYCLE REPEAT | 493 | ×1.802 | 54% |
| NAIVE | 493 | ×1.874 | 32% |

**5 years: every eligible method, weekly tests since 2016-07-10** (typical miss = 10^median |log10 error|; lower is better)

| method | tests | typical miss | forecast above outcome |
|---|---|---|---|
| B-LINE **(winner)** | 285 | ×1.399 | 47% |
| C-K75 | 285 | ×1.428 | 33% |
| C-LINE | 285 | ×1.705 | 75% |
| NAIVE | 285 | ×7.340 | 1% |

Not eligible here: CYCLE REPEAT, C-PULL, C-ENS, B-PULL, B-ENS (undefined on some test dates: too little history before them, or longer than the four-year replay).

Report only, decides nothing: B-PULL scored ×1.314 against the winner's ×1.397 on the 284 of 285 test dates where it is defined; the rule fixed before the tests left it out because it is undefined on 2016-07-10 (fewer than 365 past pairs).

**10 years: every eligible method, weekly tests since 2013-01-06** (typical miss = 10^median |log10 error|; lower is better)

| method | tests | typical miss | forecast above outcome |
|---|---|---|---|
| B-LINE **(winner)** | 207 | ×1.488 | 81% |
| C-K75 | 207 | ×1.614 | 30% |
| C-LINE | 207 | ×2.776 | 97% |
| NAIVE | 207 | ×201.836 | 0% |

Not eligible here: CYCLE REPEAT, C-PULL, C-ENS, B-PULL, B-ENS (undefined on some test dates: too little history before them, or longer than the four-year replay).

### Today's gap to the trend vs the tested gaps

Gap = log10 price minus the trend fitted on data up to that day (block clock for the B- methods, calendar for PULL-VOL), at every
test date of the period the method was picked on. The page warns when today's gap lies outside the tested ones.

| length | method | trend | gap on 2026-12-19 | lowest tested (date) | highest tested (date) | test dates |
|---|---|---|---|---|---|---|
| 1 week | PULL_VOL | calendar | -0.498 (×0.32) | -0.503 (×0.31) (2026-12-06) | +0.807 (×6.41) (2017-12-17) | 544 |
| 6 months | B_ENS | block | -0.441 (×0.36) | -0.369 (×0.43) (2023-01-01) | +0.855 (×7.16) (2017-12-17) | 520 |
| 1 year | B_ENS | block | -0.441 (×0.36) | -0.369 (×0.43) (2023-01-01) | +0.855 (×7.16) (2017-12-17) | 493 |
| 5 years | B_LINE | block | -0.441 (×0.36) | -0.296 (×0.51) (2016-08-28) | +0.855 (×7.16) (2017-12-17) | 285 |
| 10 years | B_LINE | block | -0.441 (×0.36) | -0.543 (×0.29) (2015-08-30) | +0.869 (×7.40) (2013-12-01) | 207 |

### Recent record, 6 months and 1 year

The last 12 finished weekly tests on the picking period, each against the range built only from the errors finished before it.

| length | tests started | range held | missed below | missed above | forecast above the outcome |
|---|---|---|---|---|---|
| 6 months | 2026-04-05 to 2026-06-21 | 9 of 12 | 3 | 0 | 7 of 12 |
| 1 year | 2025-09-28 to 2025-12-14 | 10 of 12 | 2 | 0 | 7 of 12 |

<!-- tables:end -->

Not investment advice. Past results don't promise future returns.
