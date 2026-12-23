# How the live forecaster's choices were tested

The page in `../docs/` forecasts the bitcoin price 1 day, 1 week, 1 month, 3 months, 6 months, 1 year, 5 years and 10 years ahead,
plus an untested 20-year row. Each tested length's method was picked by scoring forecasts made on past dates, and the page prints
how often that method's range held wherever that can be measured. Six of the eight methods were picked by rules written down before the
first results. The methods at 1 month and 3 months replaced the first ones on December 21, 2026, after those results and on the same
price history (`UPDATE-2026-12-21.md`). At 1 day, 1 month and 3 months the middle is today's price and the page leads with the range. This folder holds the tests, the three specifications they implement, the code that turns their results into
`../docs/params.json`, and the twin test showing the page computes exactly what the tests computed. All of it is CC0, like the rest of
this repository. The data is not: see Data below.

## Reproduce it

Needs Python 3.9+ with numpy and scipy, and Node 18+ for the last step.

```
cd method
python3 get_data.py --end 2026-12-19      # Coin Metrics community data, 2009-01-03 .. 2026-12-19, into data/; prints its sha256
python3 test_nearterm.py                  # 1 day .. 3 months, about 15 s; writes data/params-nearterm.json, data/nearterm/results.json
python3 test_horizons.py                  # 6 months .. 10 years, about 10 s; writes data/params-horizons.json, data/horizons/results.json
python3 y20.py data/coinmetrics-btc-2026-12-19.json   # 20 years (untested), controls C0-C8; writes data/y20/results.json
python3 build_params.py --out /tmp/params.json     # also reads zoo/results.json and the committed outputs of the scripts below
cmp /tmp/params.json ../docs/params.json && echo "identical to the page's settings"
node twin_test.mjs                        # the page's maths (docs/forecaster.js) = live_reference.py, to 1e-9 and to the dollar
```

To re-create the committed files too, run the zoo first (`zoo/CONTRIBUTING.md`), then:

```
python3 near_update.py                    # the 1-month and 3-month method and every version tried; writes near_update.json
python3 dvol_blend_test.py                # the page's ranges with half of their variance from DVOL; writes dvol_blend_test.json
python3 dvol_weekday_check.py             # the same test from every start day, added after its results; writes dvol_weekday_check.json
python3 sweep_weekday_check.py            # the 1-year comparison from every start day, added after its results; writes sweep_weekday_check.json
python3 gate_audit.py                     # how strict the first run's bar was; writes gate_audit.json
python3 challenge_gate.py                 # the bar from now on, with planted good and bad challengers
python3 near_grid.py 30                   # 125 settings of the 1-month method, and again with 90; writes near_grid-30.json, near_grid-90.json
python3 random_price_test.py 2000         # could chance produce these leads? writes random_price_test.json
python3 growth_curves.py gompertz 365     # each curve and length in turn (docstring), then with no arguments; writes growth_curves.json
python3 ema100_test.py score              # the 100-week average cycle map at six lengths; writes ema100_test.json
python3 range_test.py                     # twelve ways to size the 6-month and 1-year range, and the 50% range; writes range_test.json
python3 range_robust.py                   # the 13th version (used since December 21, 2026), window lengths, seven start days; writes range_robust.json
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

**1 month and 3 months, since December 21, 2026** (`near_update.py`, `UPDATE-2026-12-21.md`). RW-TERM: today's price; the jumpiness σ²
(EWMA, λ = 0.94) is moved toward the mean squared daily log10 return of the last 365 days, v = slow + k·(σ² − slow) with
k = (1 − 0.94^h) ÷ (0.06·h), and s = √(h·v). Range = today's price moved by s times the 10th and 90th percentiles of past moves ÷ s,
from the last 1,461 days with an outcome known at the test date. k is an assumed fade: the variance is taken to move toward the one-year
average by a factor of 0.94 a day, the same constant that smooths σ². On the same weekly tests its score is 0.3408 against 0.3827 for the
first method at 1 month (10.9% better, held 78.4%) and 0.6230 against 0.7717 at 3 months (19.3% better, held 75.8%; over all seven weekday starts 75.8% on average, 74.6% at the lowest). It was chosen
after seeing results on this history; `UPDATE-2026-12-21.md` lists every other version tried and what could be wrong with the choice.
Both methods are scored at every data refresh, on test dates after December 19, 2026; once 26 weekly tests have finished at a length, the first
method returns there if its average score is better. What follows is the first test, as run.

**The 6-month and 1-year range, and the 50% range, since December 21, 2026** (`range_test.py`, `range_robust.py`; `build_params.py`
rule 18). The middles did not change. The upper end now comes from the errors of the last four years; the lower end is the lower of that
pool's 10th percentile and the one since 2016. This came after the first results, on the same history. The section "Tighter ranges
(December 21, 2026)" below has all thirteen versions, what passed, and what could be wrong with the choice.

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
mean score, but not by enough to pass it, so RW-VOL was used there (at 1 month and 3 months until December 21, 2026).

**20 years** (`y20.py`, `PREREG-20y-2026-12-21.md`, frozen and published before any matched-set result; copied here unedited,
and `y20.py` stops unless the file's sha256 is `0b94f55b8b72ffea8d36fcc8b721d06ea5c82a54228103813d188f89a6984655`). No 20-year
outcome exists, so this row is untested. Middle = B-LINE (below) at 7,305 days. Range: past B-LINE forecasts from weekly test dates
since 2013-01-06, at lengths of 1, 2, 3, 4, 5, 7 and 10 years, matched to today's 20-year reach in three ways, each kept within
0.70 to 1.30 times today's value: e = log10((H_t + 144·h) ÷ H_t) ÷ log10(H_t ÷ H_0), the step Δx = log10((H_t + 144·h) ÷ H_t),
and r = h ÷ days of price history at t (H = block height, H_0 = the height on 2010-07-18); every 10-year test is a fourth set. A
matched set with fewer than 104 distinct test dates, or whose outcomes span less than its longest length, is dropped. With error =
forecast − actual in log10, range = middle × 10^(−highest 90th percentile) to × 10^(−lowest 10th percentile) across the sets.
Matched middle = middle × 10^(−median error) over the three matched sets; the page also says how often those forecasts ran high
and how many separate stretches of history they cover. The page's 20-year sentences are the spec's section 6, filled from
`data/y20/results.json`; the matched middle and the gold comparison are refilled from the live price with the frozen multipliers.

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
nothing. Range = the 10th to 90th percentiles of the winner's errors there (at 6 months and 1 year, until December 21, 2026). "Range held" = walk-forward coverage: at each test date
with at least 30 earlier finished errors, does the outcome fall in the range built from those earlier errors? At 5 and 10 years no
test date has 30 earlier finished errors, so coverage cannot be measured yet.

## How the page uses the results (`build_params.py`)

- The page body gives the forecast, the range, the tested share, the recent record and one line on the method. Every detail behind those
  lines is in the fold-out at the bottom, "The fine print: how to rebuild or beat this forecast (for people and AI)"; this file calls
  it the rebuild notes. Its first part, "Past tests at this length, in full", follows the length chosen at the top.
- The three numbers in the box above "How it did in past tests" (rule 20). 5,999: the daily closing prices (PriceUSD) from 2010-07-18 through 2026-12-19, with no
  day missing; the 6,560 daily block counts since 2009-01-03 are extra. 56: the outside models and indicators in `zoo/results.json` with a scored
  forecast at one length or more (56 at 1 day and 1 week, 53 at 1 month and 3 months, 52 at 6 months and 1 year, 21 at 5 years, 17 at
  10 years), versions of 24 separate ideas; three have 2 or 3 test dates so far. 168,156: their test dates added up over the lengths.
  Test dates are weekly, so above 1 week the tests overlap: this counts comparisons with the real price, not separate stretches of
  history. Left out here and in every count on the page: R1 and R2, this project's own regime rules; B_LINE, the page's own method at 5,
  10 and 20 years; and the other versions tried of the page's own methods. `zoo/RESULTS.md` also scores those three entries, so its
  counts are 3 higher from 1 day to 1 year and 1 higher at 5 and 10 years.
- The subtitle's claims (since 2026-12-23; the fine print defines them, and rule 19 stops the build when one is not true). "Matching or beating every free public model
  we tested": on the test dates used here, no outside model did clearly better at any length up to 1 year (a lower score with the whole 90% interval below zero).
  Some scored better by a margin too close to call: 12 of 56 at 1 day, 5 of 56 at 1 week, 1 of 53 at 1 month and at 3 months, 4 of 52 at 6 months.
  The closest is DVOL at 1 day, which counts here from 2022 on. Counted from its first value, 2021-03-24, it did clearly better (0.00303 lower, 90% interval 0.000687 to 0.00551,
  299 tests). With a test starting every day since then it did worse (0.00073 higher, 2,096 tests). At 10 years 3 of 17 scored better, on tests that cover less than one
  separate 10-year stretch, too few to decide. "Free public model" means the 56 outside models and indicators; 27 of them are public indicators run through this project's correction
  rule. "More accurate than 100% of them at 1 year": the page's method scored better than all 52, 37 clearly and 15 by a margin too close to call, in tests that start on Sundays.
  With a test starting every day it also beat the 33 rerun (`sweep_weekday_check.py`), the closest by 0.3%; the other 19 need a new fit for every date. On some single weekdays AHR999, MACD_12_26_9 and PUELL
  each scored better, by up to 2.9%. "A dedicated model built for that
  horizon": some lengths share a method (RW-TERM at 1 month and 3 months, B-ENS at 6 months and 1 year, B-LINE at 5 and 10 years), and each has its own range, from past
  price swings or past errors at that length.
- "The best model for each length" (the fine print) means the one picked after these tests. At 6 months, 1 year and
  10 years it also had the best score of all the project's own methods. At 1 day and 1 week a later version (RW-TERM) scored better by
  less than 1%: 0.0584 against 0.0587, and 0.1467 against 0.1480. At 1 month and 3 months, 69 and 34 of the 125 settings of RW-TERM
  scored better than the ones in use (`near_grid.py`). So did the fixed band (N2: 0.3384 against 0.3408, and 0.5964 against 0.6230), but its
  range came from the full history, so it had seen the outcomes it was scored on. At 5 years B-PULL did better, on 284 of the 285 test dates; the rule fixed before the
  tests left it out for the missing one. The lowest share of outside models beaten is 44 of 56 (79%), at 1 day; the table under "The
  counts and shares in the page's short sentences" has all eight.
- "80% range" where the measured share of tests the range held is 75–85%, "Likely range" where it is outside that, and "Range" at 5, 10
  and 20 years, where it cannot be measured. The card prints the measured share; at 5 and 10 years it gives the number of past tests
  whose misses the range comes from (the middle 80% of them).
- 50% range (rule 18): shown where it held in 45% to 55% of the weekly tests: 1 week, 1 month, 3 months and 6 months. It held in 39.6% at
  1 day and 65.0% at 1 year, so it is left out there. At 1 week, 1 month and 3 months the card leads with it, named beside the date,
  and with its growth, then gives its share and the 80% range. At 6 months and longer the card leads with the forecast.
- The chart: at the target date, the shaded range is the tested one. Between today and that date it follows the forecast line, at a
  distance that grows with the square root of time. That shape is for the drawing and was not tested. At 5, 10 and 20 years the chart
  shows the range at the target date and nothing in between.
- Wherever the method's middle is today's price (1 day, 1 month and 3 months; read from `params.json`), the card gives a range and says
  why: the share of all start days since 2016 with a higher close that much later, each between 40% and 60% (rule 19; the build stops
  outside that). The rebuild notes state that the forecast is today's price.
- The counts (rule 19): "more accurate than", "scored better than" and "beat" count every model and indicator scored at that length with
  a worse score than the page's method, close calls included. The generated section "The counts and shares in the page's short
  sentences" below has them per length. The build stops when a length beats fewer than 3 out of 4 of them, when an outside model does clearly better
  at a length up to 1 year, or when one scores lower at 1 year.
- 20 years (rule 11): the growth curve's value, the range (labelled "Range"), the yearly growth, the gold multiple stated from the live
  curve (k to two significant figures), the lowest and highest of the 2046 listing (all of it is in the rebuild notes) and no scorecard. The five sentences of `PREREG-20y-2026-12-21.md` section 6
  are in the rebuild notes, verbatim, filled at the 2026-12-19 close. `twin_test.mjs` checks the page's 20-year point, range,
  matched middle and gold multiple on the 2026-12-19 close against `data/y20/results.json`.
- "How long past bear markets stayed below the realized price" (rule 12, report only; it decides nothing and was written before any count).
  Realized price = PriceUSD ÷ CapMVRVCur, so a day is below when CapMVRVCur < 1. Below-days less than 365 days apart form one
  stretch; a stretch still open at the data's last day is today's run; a finished stretch with at least 30 below-days is a bear
  (shorter ones are listed separately). Per bear: first and last day below, days below (a count of days, not the calendar span),
  lowest CapMVRVCur and its date, days from the first day below to that low, and the price 90, 180 and 365 days after the bear's
  n-th day below (n = today's count) as a multiple of the price that day. On the 2026-12-19 data: 152, 304, 140 and 179 days below;
  the 2018–20 stretch includes 6 days in March 2020, 346 days after its previous day below, which the page names. Four bears are
  too few to forecast from (said in the rebuild notes). The zoo's rules file (`zoo/PROTOCOL.md`) joined spells less than 120 days
  apart, which gives 134 days for that bear; the page's 365-day rule gives 140.
- The fine print, from "Data" on: the data fetch, the notation (day 0 =
  2010-07-18; H = end-of-day running total of BlkCnt; one percentile rule for the page's figures, element ⌊p·(N − 1)⌋ of the
  ascending list), the today
  rule and its failure cases, each length's formula and parameters (generated from `params.json`, printed at full precision), how
  each length was tested, the 20-year and realized-price rules in full, the files to run in order, and how to send a challenge. A
  literal reading of it, with no code, reproduces every figure on the page to the dollar (checked 2026-12-21).
- The page shows a short table: this method, the range from all past moves and Cycle Repeat at 1 day to 3 months, every row at 6 months
  and longer. The full scorecard is in the rebuild notes. 1 day to 3 months: on the weekly tests since 2016 (the ones the pick used), the range score (mean interval score),
  the share of tests the range held and the typical miss (10^median |log10 error| of the middle), for the method shown, the other
  three candidates and Cycle Repeat; at 1 month and 3 months also the first method, labelled "First method (until Dec 21, 2026)". 6 months to 10 years: per test period with at least 52 test dates, the typical miss of the
  method shown, the runner-up (5 and 10 years), Cycle Repeat (where it is defined) and "price stays put"; at 5 years, the B-PULL note.
- Trend gap. For a method built on a trend (PULL-VOL: calendar; B-ENS, B-LINE: block clock), `build_params.py` stores the lowest and
  highest gap to that trend (log10 price minus the trend fitted on data up to that day) over the test dates of the period the method
  was picked on (since July 2016, or January 2013 at 10 and 20 years), and the gap on the stored close. Where that close lies outside
  the span, the rebuild notes name the length and say the method has never been tested from there. On
  the 2026-12-19 close the block-clock gap is −0.441 (price about 0.36 times the trend), below the lowest tested gap at 6 months and
  1 year (−0.369, 2023-01-01) and at 5 years (−0.296). The 10-year tests (since 2013) reached −0.543
  (2015-08-30) and the 1-week calendar gap at a test date reached −0.503 (2026-12-06), so at those lengths the close was inside.
- Where the method's forecast was above the real price in more than 70% of the tests it was picked on, the card says so as a
  record (10 years: 81%). At 5 and 10 years the range line says why the range reaches further one way than the other: its two ends come
  from the forecast's own past misses, so it is not centered on the forecast. At 10 years that sentence carries the 81%; at 5 years (upper
  end more than 1.5 times as far away as the lower, on a log scale) it says the biggest surprises were on the upside: of the 50 largest
  misses in 285 tests, the price ended above the forecast in 44. Where those tests span fewer than 3 separate stretches of that length (5 and 10 years), the rebuild notes
  say so.
- The 1-year line on chance (rule 16, in the rebuild notes): the number of the 2,000 simulated prices whose best of 8 methods led steady growth by at
  least the page's own 1-year lead, from `random_price_test.json`.
- "This range held in X% of N weekly tests on past dates": weekly tests overlap, so at 1 year the 389 tests cover about seven separate
  years. The rebuild notes add that 58 of the 59 misses at 1 year were prices below the range.
- Recent record: 1 day to 1 month, every daily test date since 2026-10-01 whose outcome is known; 6 months and 1 year, the last 12
  finished weekly tests, each against the range built only from the errors finished before it. The card gives the share, with the start
  date and how far bitcoin fell since it at 1 day to 1 month; the rebuild notes give the counts, the dates and how many ran high.
- 6 months and 1 year (B-ENS): a note that part of the method replays the last four years, so the forecast updates each day as
  that window moves. The page does not smooth this, so it stays the method that was tested.
- The box above "How it did in past tests" (rules 10, 13 and 19, added after the results; reworded 2026-12-21, recounted 2026-12-22 and 2026-12-23) gives two counts: 52 at 1 year, and 52 at 1 month
  and at 3 months. Both hold every outside model that scored worse, close calls included. Until 2026-12-23 the second held only those that did clearly worse; the
  two were equal until then. Behind them, in the rebuild notes: at 1 year, none of the 52 outside bitcoin
  price models and indicators scored on the page's weekly tests since 2016 beat the method shown (37 clearly worse, 15 too close to
  call, 0 lower). The 6 that count (4 distinct ideas; each rebuilt from its formula and matched to a figure its own source
  published) all scored clearly worse than the method shown (B-ENS, typical miss ×1.36 on the 493 weekly tests since 2016). The
  notes also say that at 1 month and 3 months 51 of the 53 scored did clearly worse (against RW-TERM, from `near_update.json`). The box links
  the full list of 128 (`zoo/RESULTS.md`), and the notes link the 68 that could not be tested (`zoo/untestable.json`, with each reason).
  The 52 include public indicators run through this project's correction rule
  (family B), so the box says "models and indicators", not "public models". In the rebuild notes, each length gets one line from
  the same results: 1 day to 1 year, how many count, how many scored clearly worse, how many were too close to call, and which
  counted rivals scored lower, by name (DVOL, the options market's volatility gauge, on its dates from 2022, at 1 day to 3 months;
  EUTHYMIA at 1 day), with "Both leads are too small to call" at 1 day, "Its lead is too small to call" at 1 week (every one of those 90% intervals
  includes zero), and at 1 month and 3 months also "and its data terms don't allow a public page to use it"; 5 and 10 years,
  how many scored worse and lower (LPPL_PERRENOD_M1A at 10 years). The rebuild notes list what other public models give for 2046
  and how each MVRV and realized-price entry scored; the page body gives the range of the first and one sentence on the second. All of it is read from `zoo/results.json` by
  `build_params.py` (rule 13), and from `near_update.json` at 1 month and 3 months (rule 15); the scoring rules are `zoo/PROTOCOL.md`, the full tables `zoo/RESULTS.md`, and how to test another model
  `zoo/CONTRIBUTING.md`. The count of successful challenges is kept by hand in `build_params.py` (`CHALLENGES`; 0 as of
  2026-12-21); a challenge succeeds when a model passes all seven rules of `CHALLENGE-RULES.md` (version 1.2). That bar replaced the first
  run's (`zoo/PROTOCOL.md` § 7.1), whose luck test let rivals that score far worse drown out a real improvement.
- How strict the first run's bar was (rule 14, report only, added after the scoring): `gate_audit.py` recomputes, from the zoo's own per-date
  losses, the reality check (it must equal `zoo/results.json`), the lead a rival on every test date needs for p < 0.05, the
  reality check over each lower rival alone, and a studentized version; `build_params.py` copies `gate_audit.json` into
  `params.json` and the page's rebuild notes print it ("Rival tests in full"). Its figures at 1 month and 3 months are against the first method. The bar's reality check is diluted by the far-worse
  counted rivals: at 1 day, 1 week and 1 year the lead it needs exceeds the method's own whole score, so no rival could pass there;
  alone, DVOL gives p 0.0045 and EUTHYMIA 0.0255 at 1 month; studentized, p is 0.0115 at 1 month, 0.069 after a Bonferroni
  correction over all 6 decided lengths. Under that rule no rival replaced a method in the first run. This weakness was found
  after the scoring.
- Growth: under the card's price at every length and, rounded to a whole percent, under every length button. From 1 year on it is the
  yearly growth (CAGR) from today's price to the forecast and its range ends, (target ÷ today's price)^(365.25 ÷ days) − 1; shorter
  lengths show the plain change, because a yearly rate worked out from a day or a month turns a small move into a huge figure. Where
  the card leads with a range (up to 3 months), the growth is a range too. Under the buttons it runs from the low end to the high end
  of a range at every length (since December 23, 2026; before that, one figure from 6 months on): up to 3 months the range the card
  leads with, and from 6 months on the range on the card's growth line. Once the reader enters an average price and a start date in
  the growth calculator, all of these figures count from that price and date to the target date (yearly when that span is 365 days or
  more), and the page says so beside them; a link switches back to today's price. The
  reader's price and date stay in the browser (no storage, no requests). Each button names the unit under its range: "in total"
  for a span under 365 days, "a year" for the rest.

## Presentation notes (2026-12-21, at the owner's request; no frozen rule or result changed)

- `zoo/PROTOCOL.md` § 7.3 places a rival that scored lower in the case box. The box now covers 1 year, where none scored lower, and the
  count that scored worse at 1 month and 3 months;
  the counted rivals that scored lower at other lengths are named in the rebuild notes.
  That section of PROTOCOL.md is unedited.
- `zoo/PROTOCOL.md` § 10 gives the line "the middle is today's price: no tested method beat 'no change' at this length". At 1 month
  EUTHYMIA and DVOL scored lower than the first method's "no change" with 90% intervals below zero (DVOL also at 3 months), so that
  line was not true of the rival models; the card gives a range around today's price and says why.
- The 20-year card's wording differs from `PREREG-20y-2026-12-21.md` § 6: it states the forecast, the range and the gold multiple
  with one plain line ("Bitcoin has no 20-year record to test this on yet, so this extends the 10-year forecast's growth curve.") in place
  of the § 6 sentences, and labels the range "Range". The § 6 sentences appear verbatim in the rebuild notes (20 years).
  The spec is unedited.
- Two notes on that spec's § 6 wording and set, also in the rebuild notes: 100 of the 207 past 10-year forecasts match today on none
  of the three measures (reach, step, ratio). They are in because the full 10-year record is a set of its own, so that the 20-year range
  can't be narrower than the 10-year one. The low end of the range comes from that record.
- 2026-12-22: the page's counts leave out this project's own entries (R1, R2 and B_LINE; before that, 52 at 1 year and 51 at 1 month and 3 months),
  and the highlighted note about today's gap to the growth curve came off the card; the rebuild notes keep that fact ("Limits of the tests").
- 2026-12-23: three more outside models were scored under Amendment A3 of `zoo/PROTOCOL.md`: GARCH_11_T, TSMOM and NVT_SIGNAL (`zoo/PREREG-2026-12-23-PASS3.md`). The outside count went from 53 to 56, and from 49 to 52 at 1 year.
  None of the earlier 57 entries' results changed in any digit. The same note records a test that mixed DVOL into the ranges (`dvol_blend_test.py`). No forecast or range on the page changed;
  the fine print gained a passage on DVOL at 1 day and one on the weekday the 1-year tests start on.
- 2026-12-23, page v3.1: layout only; no forecast, range or test figure changed. The page now carries a version line at the top (v3.0 = the page
  published on December 23, 2026, before this change), a growth range under every length, and the box with the three numbers right above "How it did in
  past tests" instead of in the header. The calculator's date box now keeps a year while it is being typed.
- 2026-12-23: a fix for anyone who rebuilds this. `test_horizons.py` now also writes one result under the name `zoo/run.py` reads; before, `run.py` stopped with a KeyError on a fresh copy.
- The card body states figures without caveats; every caveat it used to carry is in the rebuild notes ("Limits of the tests",
  "20 years", "Rival tests in full"), complete.
- DVOL's lower score at 1 day is not an established lead: its 90% interval reaches zero, and its sign changes when the weekly
  tests start on other weekdays (`gate_audit.json`, `weekday`). The rebuild notes say so.
- `PREREG-20y-2026-12-21.md` is published unedited, because `y20.py` and `stage_repo.py` pin its sha256. Its § 1 (what was known
  before freezing) cites an earlier working file that is not in this repository (RESULTS-longrun-2026-12-02) and says "my own
  blind draft", in its author's voice. Sections 2 to 7, the rules themselves, run on the public data and code here.

## The today rule (page and `live_reference.py`)

1. History = complete UTC days; a trailing row with no block count (the unfinished day) is dropped.
2. The live price stands in for today's close, at today's UTC date, with the live block height (mempool.space; if that fails, the
   last height + 144 per day).
3. If the history is 2 or 3 days late, the days in between carry the last close forward and the new blocks are split evenly:
   day j of g gets int(B·j/g) − int(B·(j−1)/g).
4. If the price history does not load, or ends more than 3 days ago, the page shows "Price history unavailable right now" and no
   forecast. If the live price fails, the forecast starts from the last daily close only when that close is yesterday's; otherwise
   no forecast is shown. A live price counts as failed once it is over 10 minutes old or from an earlier UTC day.
5. Jumpiness σ uses complete days only. The page reloads the price history every hour.

## Files

- `get_data.py` downloads the data. `core.py` data loading, calendar trend, pull, echo, Cycle Repeat.
  `test_planc_trend.py` block-clock functions (an earlier trend test; its own main run is not needed here).
- `PREREG-nearterm-2026-12-20.md`, `PREREG-horizons-2026-12-20.md` the specifications, written before any result.
  `PREREG-20y-2026-12-21.md` the 20-year specification (unedited) and `y20.py` its run.
- `test_nearterm.py`, `test_horizons.py` the two tests. `build_params.py` results → `../docs/params.json`, and the tables below.
- `live_reference.py` the page's maths in Python (with the today rule). `twin_test.mjs` page = Python, to the dollar.
- `zoo/` the rival-model tests (the "model zoo"): `PROTOCOL.md` (the rules, frozen before any rival was scored), `CONTRIBUTING.md`
  (how to submit, run or add a model), `run.py` and `models/` (one file per model), and the scoring run the page reads,
  `results.json` with `RESULTS.md` (`page_counts.py` adds the page counts). `build_params.py` reads `zoo/results.json` (rule 13).
- `CHALLENGE-RULES.md` what a challenger has to pass, and `challenge_gate.py`, which tests it (run after `zoo/run.py`).
- `zoo/PREREG-2026-12-23-PASS3.md` the plan, written before any score, for the three models added on 2026-12-23, their variants (`zoo/pass3_sensitivity.py`) and `dvol_blend_test.py`
  (the page's ranges with half of their variance from DVOL, the options market's volatility gauge). `dvol_weekday_check.py` repeats that test from every start day; it was written after the
  results and decides nothing. So does `sweep_weekday_check.py` for the 1-year comparison. Each has its `.json` output. `build_params.py` reads the last three for two paragraphs of the fine print (rule 19).
- `UPDATE-2026-12-21.md` the new method at 1 month and 3 months, `near_update.py` its test, and `near_update.json` its output, which
  `build_params.py` reads (rule 15).
- `near_grid.py`, `near_grid-30.json`, `near_grid-90.json` 125 settings of the 1-month and 3-month method.
- `ema100_test.py` and `ema100_test.json`: a published cycle-low tracker, tested after the first list was scored.
- `range_test.py` and `range_robust.py`, each with its `.json` output: the tighter ranges and the 50% range. `build_params.py` reads them (rule 18).
- `random_price_test.py` and `growth_curves.py`, each with its `.json` output: the two checks under "Could chance produce these leads?"
  and "Growth that levels off" below. `build_params.py` reads them (rule 16).
- `forecast-log.csv` every forecast, from the stored close at each data refresh (`added` is the UTC date the row was written). Old rows
  are never edited, and anyone can score them later. `python3 build_params.py --log forecast-log.csv` appends to it, and stops if a line
  was changed or removed since the last append (`forecast-log.check.json` holds the row count and sha256). Rows whose note says replaced hold the ranges used before the changes of 2026-12-21.
  The log has no 50% range: its columns were fixed at the first row, and a new column would change every old row.
- `gate_audit.py` how strict the first run's bar was (rule 14; run after `zoo/run.py`, it reads `zoo/cache/`), and its output
  `gate_audit.json`, which `build_params.py` reads.

## Results

<!-- tables:start -->
Generated by `build_params.py --tables` from `data/nearterm/results.json`, `data/horizons/results.json`, `data/y20/results.json` and the data file (data through 2026-12-19, last close $47,070).

### 1 day to 3 months: what the page uses

| length | method | range held (weekly tests since 2016-07-10) | label | recent record (daily tests since 2026-10-01) | from the last close |
|---|---|---|---|---|---|
| 1 day | RW_VOL | 73.4% of 545 | Likely range | 77.2% of 79 (missed below 15, above 3) | $47,070 ($45,018 – $49,485) on 2026-12-20 |
| 1 week | PULL_VOL | 82.7% of 544 | 80% range | 71.2% of 73 (missed below 21, above 0) | $48,195 ($41,203 – $55,729) on 2026-12-26 |
| 1 month | RW_TERM | 78.4% of 541 | 80% range | 22.0% of 50 (missed below 39, above 0) | $47,070 ($37,823 – $65,339) on 2027-01-18 |
| 3 months | RW_TERM | 75.8% of 533 | 80% range | — (none finished yet) | $47,070 ($34,497 – $77,581) on 2027-03-19 |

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
| RW-TERM: price stays put, range from the last four years of swings, sized to recent and one-year jumpiness **(used since 2026-12-21)** | 541 | 0.3408 | 78.4% | ×1.640 | ×1.132 |
| RW-VOL: price stays put, range sized to recent jumpiness (EWMA) **(first method, until 2026-12-21)** | 541 | 0.3827 | 79.9% | ×1.787 | ×1.132 |
| RW-PLAIN: price stays put, range from all past same-length moves | 541 | 0.3602 | 90.0% | ×1.999 | ×1.132 |
| ENS-VOL: trend pull + cycle echo, jumpiness-sized range | 541 | 0.4131 | 88.5% | ×2.032 | ×1.147 |
| PULL-VOL: trend pull, jumpiness-sized range | 541 | 0.3802 | 86.1% | ×1.867 | ×1.126 |
| CYCLE REPEAT: replay of the last 210,000 blocks | 541 | 0.5652 | 92.2% | ×3.023 | ×1.222 |
| FIXED BAND: trend pull + cycle echo, fixed range from an earlier full-history backtest | 541 | 0.3384 | 77.4% | ×1.647 | ×1.147 |
| WALK-FORWARD BAND (post-hoc): trend pull + cycle echo, range from its own earlier misses | 541 | 0.3699 | 88.9% | ×2.003 | ×1.147 |
| RW-VOL with moves pooled from 2016 (post-hoc, never picks) | 536 | 0.3740 | 74.4% | ×1.651 | ×1.132 |

Post-hoc rows were added after the first results (labelled so in the test output); they could not change the pick unless they passed
their own stricter rule, and none did. RW-TERM came later, also after the results: see `UPDATE-2026-12-21.md`.

**3 months: every model, weekly tests since 2016-07-10** (interval score: lower is better; it charges for width and 10× for a miss)

| model | tests | interval score | range held | typical range width | typical miss of the middle |
|---|---|---|---|---|---|
| RW-TERM: price stays put, range from the last four years of swings, sized to recent and one-year jumpiness **(used since 2026-12-21)** | 533 | 0.6230 | 75.8% | ×2.872 | ×1.289 |
| RW-VOL: price stays put, range sized to recent jumpiness (EWMA) **(first method, until 2026-12-21)** | 533 | 0.7717 | 83.3% | ×3.661 | ×1.289 |
| RW-PLAIN: price stays put, range from all past same-length moves | 533 | 0.7202 | 91.2% | ×4.249 | ×1.289 |
| ENS-VOL: trend pull + cycle echo, jumpiness-sized range | 533 | 0.7676 | 93.8% | ×4.178 | ×1.250 |
| PULL-VOL: trend pull, jumpiness-sized range | 533 | 0.8100 | 92.5% | ×4.529 | ×1.273 |
| CYCLE REPEAT: replay of the last 210,000 blocks | 533 | 1.0814 | 94.6% | ×9.478 | ×1.478 |
| FIXED BAND: trend pull + cycle echo, fixed range from an earlier full-history backtest | 533 | 0.5964 | 79.5% | ×2.374 | ×1.250 |
| WALK-FORWARD BAND (post-hoc): trend pull + cycle echo, range from its own earlier misses | 533 | 0.6839 | 88.2% | ×3.346 | ×1.250 |
| RW-VOL with moves pooled from 2016 (post-hoc, never picks) | 520 | 0.7784 | 72.7% | ×2.780 | ×1.291 |

Post-hoc rows were added after the first results (labelled so in the test output); they could not change the pick unless they passed
their own stricter rule, and none did. RW-TERM came later, also after the results: see `UPDATE-2026-12-21.md`.

### How often the price ended outside the range, per tested length

Weekly tests overlap when the length is over a week, so they cover far fewer separate stretches than tests.

| length | tests with a range | ended below | ended above | separate stretches |
|---|---|---|---|---|
| 1 day | 545 | 76 (13.9%) | 69 (12.7%) | 545.0 |
| 1 week | 544 | 52 (9.6%) | 42 (7.7%) | 544.0 |
| 1 month | 541 | 66 (12.2%) | 51 (9.4%) | 126.2 |
| 3 months | 533 | 70 (13.1%) | 59 (11.1%) | 41.5 |
| 6 months | 443 | 37 (8.4%) | 23 (5.2%) | 17.2 |
| 1 year | 389 | 58 (14.9%) | 1 (0.3%) | 7.5 |

6 months and 1 year: the range used since 2026-12-21 (section "Tighter ranges" below).

### The counts and shares in the page's short sentences (`build_params.py` rule 19)

"More accurate than" and "beat" count the outside models and indicators scored at that length (published models, and public indicators run through
this project's correction rule) with a worse score than the page's method on the test dates both have, close calls included. C_LINE (the calendar
power law) and CYCLE_REPEAT are public models that the page's methods also use as parts; they are in the count.

| length | others scored | page's method scored better than | of those, clearly | too close to call | scored lower than the page's method |
|---|---|---|---|---|---|
| 1 day | 56 | 44 | 38 | 6 | 12: AHR999, BOLLINGER_PB, BPT_BANDS, DVOL, EUTHYMIA, FEAR_GREED, HASH_RIBBONS, MACD_12_26_9, PI_CYCLE, PI_CYCLE_BOTTOM, PUELL, TSMOM |
| 1 week | 56 | 51 | 44 | 7 | 5: DVOL, FEAR_GREED, MACD_12_26_9, MA_50_200, PUELL |
| 1 month | 53 | 52 | 51 | 1 | 1: DVOL |
| 3 months | 53 | 52 | 51 | 1 | 1: DVOL |
| 6 months | 52 | 48 | 36 | 12 | 4: FEAR_GREED, HASH_RIBBONS, MACD_12_26_9, NVT_SIGNAL |
| 1 year | 52 | 52 | 37 | 15 | 0 |
| 5 years | 21 | 21 | 20 | 1 | 0 |
| 10 years | 17 | 14 | 14 | 0 | 3: DACOINMINSTER, LPPL_PERRENOD_M1A, PLANC_T4 |

Left out of these counts, and of the 56 in the page's box: R1 and R2, rules this project wrote, and B_LINE, the page's own method at 5 years, 10 years, 20 years. `zoo/RESULTS.md` carries them (59 scored entries in all). Earlier versions of the page counted them. How they did against the page's method (below zero = the entry scored lower, so better):

| length | R1 | R2 | B_LINE |
|---|---|---|---|
| 1 day | −0.0002 [−0.0017, +0.0019], 47 tests (lower) | +0.0075 [+0.0032, +0.0144], 47 tests (clearly worse) | +0.9046 [+0.7565, +1.0653], 545 tests (clearly worse) |
| 1 week | −0.0085 [−0.0162, −0.0002], 46 tests (lower) | −0.0126 [−0.0369, +0.0010], 46 tests (lower) | +0.8144 [+0.6730, +0.9697], 544 tests (clearly worse) |
| 1 month | +0.0875 [+0.0521, +0.1321], 45 tests (clearly worse) | −0.0235 [−0.0643, +0.0001], 45 tests (lower) | +0.6417 [+0.5157, +0.7809], 541 tests (clearly worse) |
| 3 months | +0.2304 [+0.0101, +0.6327], 45 tests (clearly worse) | −0.0561 [−0.1568, +0.0321], 45 tests (lower) | +0.4035 [+0.2893, +0.5318], 533 tests (clearly worse) |
| 6 months | +0.1341 [+0.0719, +0.1787], 45 tests (clearly worse) | +0.0541 [−0.0643, +0.1238], 45 tests (too close to call) | +0.0584 [+0.0007, +0.0979], 520 tests (clearly worse) |
| 1 year | +0.1844 [+0.0531, +0.3057], 45 tests (clearly worse) | +0.0290 [−0.0177, +0.0996], 45 tests (too close to call) | +0.0470 [−0.0189, +0.0896], 493 tests (too close to call) |
| 5 years | not defined | not defined | the page's method |
| 10 years | not defined | not defined | the page's method |

Share of all start days since 2016-07-10 on which the close was higher later: 1 day 52.5% of 3,814 (about 3,814 separate stretches), 1 month 56.0% of 3,785 (about 126 separate stretches), 3 months 58.6% of 3,725 (about 41 separate stretches). At these three lengths the middle forecast is today's price, because no method that moved it scored better by enough to pass the rule in use.
From the 2026-10-01 close to the 2026-12-19 close bitcoin changed by -44.5%.

The realized price and MVRV were tested in 9 ways: MVRV, MVRV_Z, MVRV_EXTREME_BANDS, REALIZED_PRICE, DELTA_CAP, TOP_CAP, INVESTOR_PRICE, R1, R2. Scored clearly lower than the page's method: R1 at 1 week on 46 tests. R1 keeps today's price as the middle and takes its range from past days on the same side of the realized price; it is scored on days below it: 1 day D -0.0002 [-0.0017, +0.0019], 47 tests, 3.62 blocks; 1 week D -0.0085 [-0.0162, -0.0002], 46 tests, 3.54 blocks; 1 month D +0.0875 [+0.0521, +0.1321], 45 tests, 3.46 blocks; 3 months D +0.2304 [+0.0101, +0.6327], 45 tests, 1.73 blocks; 6 months D +0.1341 [+0.0719, +0.1787], 45 tests, 1.73 blocks; 1 year D +0.1844 [+0.0531, +0.3057], 45 tests, 0.85 blocks. Too few separate blocks to decide, and the rule was written after its outcomes were known, so it never counts.

### The well-known models in the page's short table (`build_params.py` rule 19)

Typical miss as a percentage: "off by 36%" = ×1.36, so in half of the tests the higher of the forecast and the real price was at most 36% above the lower. Same test dates in every row of a column.

| model | 6 months (520 tests) | 1 year (493 tests) | 5 years (285 tests) | 10 years (207 tests) |
|---|---|---|---|---|
| the page's method | 31% | 36% | 40% | 49% |
| C_LINE | 57% | 59% | 70% | 178% |
| CYCLE_REPEAT | 62% | 80% | not scored on these dates | not scored on these dates |
| RAINBOW_2014 | 463% | 469% | 653% | not scored on these dates |

C_LINE = the calendar power law, refitted on every test date; CYCLE_REPEAT = a replay of the last 210,000 blocks; RAINBOW_2014 = the original 2014 rainbow regression with its published constants. Later published versions (such as SANTOSTASI_PL) are scored only from their publication on, so they are in the full list, not here. Stock-to-flow is left out of this table because the rebuild here does not reproduce its author's published slope.

### 6 months to 10 years: every length tested (the page shows 6 months, 1 year, 5 years, 10 years)

| length | chosen on (tests) | winner | typical miss | Cycle Repeat | price stays put | first range held | forecast above outcome | separate stretches | from the last close (first range) |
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

### Tighter ranges (December 21, 2026)

Rule 18 of `build_params.py`; `range_test.py` (the twelve versions) and `range_robust.py` (the 13th version and the report-only checks), each with its `.json` output. A test ends below or above the range; "held" = the share that ended inside it.

| Past errors, size, shape | 6 months: score | held | p | 1 year: score | held | p |
|---|---|---|---|---|---|---|
| test dates since July 2016, as they are, 10th to 90th percentile (the first range) | 0.6905 | 85.1% | — | 0.8196 | 78.7% | — |
| test dates since July 2016, as they are, narrowest 80% | 0.6460 | 87.6% | 0.0785 | 0.8000 | 76.3% | 0.3295 |
| test dates since July 2016, scaled by jumpiness, 10th to 90th percentile | 0.7056 | 79.5% | 1.0000 | 0.8808 | 74.8% | 1.0000 |
| test dates since July 2016, scaled by jumpiness, narrowest 80% | 0.6691 | 84.2% | 0.6835 | 0.7442 | 83.8% | 0.4695 |
| test dates since January 2013, as they are, 10th to 90th percentile | 0.8259 | 99.1% | 1.0000 | 0.9980 | 99.5% | 1.0000 |
| test dates since January 2013, as they are, narrowest 80% | 0.8137 | 97.3% | 1.0000 | 0.9381 | 99.0% | 1.0000 |
| test dates since January 2013, scaled by jumpiness, 10th to 90th percentile | 0.7506 | 93.5% | 1.0000 | 0.8120 | 97.7% | 0.9335 |
| test dates since January 2013, scaled by jumpiness, narrowest 80% | 0.7150 | 90.7% | 1.0000 | 0.7700 | 98.5% | 0.7780 |
| last four years, as they are, 10th to 90th percentile | 0.6329 | 86.2% | 0.0455 | 0.7140 | 84.6% | 0.0380 |
| last four years, as they are, narrowest 80% | 0.6272 | 84.7% | 0.4280 | 0.6790 | 84.6% | 0.0630 |
| last four years, scaled by jumpiness, 10th to 90th percentile | 0.6708 | 83.7% | 0.7670 | 0.7494 | 84.1% | 0.6765 |
| last four years, scaled by jumpiness, narrowest 80% | 0.6692 | 78.1% | 0.7955 | 0.7351 | 80.5% | 0.6255 |
| 13th version: upper end from the last four years, lower end the lower of two 10th percentiles | 0.6320 | 86.5% | — | 0.7139 | 84.8% | — |

- **What changed:** the range at 6 months and 1 year, and a 50% range at 1 week, 1 month, 3 months and 6 months. No middle changed. From the 2026-12-19 close, 6 months was $55,663 to $186,303 and is now $55,614 to $118,517; 1 year was $90,410 to $378,527 and is now $90,001 to $201,909.
- **When:** after the first results, on the same price history, because the first ranges were too wide to be useful. The twelve versions and the rule for replacing the first range were written down before those twelve were scored (range_test.py).
- **The rule:** err = actual − forecast (log10) at the weekly test dates. Upper end = Q_0.9 of the errors from test dates in the last 1,461 days. Lower end = the lower of two values: Q_0.1 of those same errors, and Q_0.1 of the errors from test dates since 2016-07-10. Range = middle + [lower end, upper end]. A past test uses only errors finished by its date and needs 52 or more in each pool.
- **The twelve versions:** three sets of past errors × two sizes × two shapes, in the table, on 443 weekly tests at 6 months and 389 at 1 year. Score = the mean 80% interval score, lower is better. Scaled by jumpiness = each error divided by the average daily swing of the year before its test date, times today’s. p = the luck test of challenge_gate.py with all twelve versions in the pool. To replace the first range, a version needed a lower score, a lower score on the later half too, a held share of 75% to 85%, and p below 0.05.
- **What passed:** at 1 year, one version: the last four years of errors, as they are, 10th to 90th percentile (0.7140 against 0.8196, held 84.6%, 59 misses below and 1 above, p 0.0380). At 6 months, none: the same version scored 0.6329 against 0.6905 with p 0.0455, but it held in 86.2%, above the written limit of 85%.
- **The 13th version:** the rule in use came from an independent review, after the twelve were scored. It keeps the lower end from rising when the last four years were kind. At 1 year it scored 0.7139 and held in 84.8% of 389 tests; at 6 months 0.6320 and 86.5% of 443. It wasn’t in the luck test, so it has no p of its own.
- **6 months missed the written limit:** the range held in 86.5% of its tests (37 misses below, 23 above), over the 85% limit. It is used anyway because it held more often than the 80% it is built for. Its label is “Likely range”, by the page’s own 75% to 85% rule.
- **What could be wrong at 1 year:** 58 of the 59 misses were prices below the range. The 156 test dates in the last four years cover only 3.0 separate years. Today’s range (high ÷ low ×2.24) is slightly narrower than the narrowest one tested (×2.29). In the tests started in 2021 it held in only 27% of 52. The p of 0.038 clears 0.05, not the 0.0083 that CHALLENGE-RULES.md asks of a challenger.
- **Seven start days (report only):** the weekly tests started on each of the seven days. 6 months: the score changed by −0.059 to −0.074 and the range held in 84.6% to 86.5%. 1 year: the score changed by −0.106 to −0.122 and the range held in 82.8% to 86.6%.
- **Other window lengths (report only):** 10th to 90th percentile of the errors from the last 2, 3, 4, 5 and 6 years. 6 months: 2 years 0.7566 (held 70.0%), 3 years 0.7104 (held 80.4%), 4 years 0.6329 (held 86.2%), 5 years 0.7034 (held 86.9%), 6 years 0.7352 (held 89.4%). 1 year: 2 years 1.0460 (held 44.7%), 3 years 0.7296 (held 68.6%), 4 years 0.7140 (held 84.6%), 5 years 0.7804 (held 85.1%), 6 years 0.7733 (held 92.8%). Four years scored best at both lengths.
- **The 50% range:** Q_0.25 and Q_0.75 in place of Q_0.1 and Q_0.9, from the same past errors (at 6 months and 1 year, the last four years). Share of tests it held: 1 day 39.6%, 1 week 51.3%, 1 month 49.7%, 3 months 46.7%, 6 months 53.5%, 1 year 65.0%. One rule decides: the page shows it where that share is 45% to 55%, so not at 1 day and 1 year.
- **2 years and longer:** no tighter range and no 50% range. At 2 and 3 years the first range’s rule held in only 48% of 307 and 26% of 203 tests, so a narrower range at 5, 10 or 20 years would not be true.
- **A detail for rebuilders:** in these two scripts 0.1 is computed as (1 − 0.8) ÷ 2, which a computer stores as 0.09999999999999998. Where N − 1 is a multiple of 10 it picks the error one place lower. With an exact 0.1 the 6-month score of the 13th version is 0.6321 instead of 0.6320; the tests held and today's ranges are the same.

The 50% range from the last close:

| length | 50% range | held (weekly tests) | ended below | ended above | on the page |
|---|---|---|---|---|---|
| 1 day | $46,287 – $48,143 | 39.6% of 545 | 165 | 164 | no |
| 1 week | $44,471 – $50,926 | 51.3% of 544 | 122 | 143 | yes |
| 1 month | $43,462 – $54,770 | 49.7% of 541 | 140 | 132 | yes |
| 3 months | $40,889 – $64,189 | 46.7% of 533 | 145 | 139 | yes |
| 6 months | $65,126 – $104,223 | 53.5% of 443 | 103 | 103 | yes |
| 1 year | $114,180 – $161,359 | 65.0% of 389 | 90 | 46 | no |

### Today's gap to the trend vs the tested gaps

Gap = log10 price minus the trend fitted on data up to that day (block clock for the B- methods, calendar for PULL-VOL), at every
test date of the period the method was picked on. The page's fine print (Limits of the tests) names the lengths where this gap lies outside the tested ones.

| length | method | trend | gap on 2026-12-19 | lowest tested (date) | highest tested (date) | test dates |
|---|---|---|---|---|---|---|
| 1 week | PULL_VOL | calendar | -0.498 (×0.32) | -0.503 (×0.31) (2026-12-06) | +0.807 (×6.41) (2017-12-17) | 544 |
| 6 months | B_ENS | block | -0.441 (×0.36) | -0.369 (×0.43) (2023-01-01) | +0.855 (×7.16) (2017-12-17) | 520 |
| 1 year | B_ENS | block | -0.441 (×0.36) | -0.369 (×0.43) (2023-01-01) | +0.855 (×7.16) (2017-12-17) | 493 |
| 5 years | B_LINE | block | -0.441 (×0.36) | -0.296 (×0.51) (2016-08-28) | +0.855 (×7.16) (2017-12-17) | 285 |
| 10 years | B_LINE | block | -0.441 (×0.36) | -0.543 (×0.29) (2015-08-30) | +0.869 (×7.40) (2013-12-01) | 207 |

### Recent record, 6 months and 1 year

The last 12 finished weekly tests on the picking period, each against the range built only from the errors finished before it (the range used since 2026-12-21).

| length | tests started | range held | missed below | missed above | forecast above the outcome |
|---|---|---|---|---|---|
| 6 months | 2026-04-05 to 2026-06-21 | 9 of 12 | 3 | 0 | 7 of 12 |
| 1 year | 2025-09-28 to 2025-12-14 | 11 of 12 | 1 | 0 | 7 of 12 |

### 20 years (untested; `PREREG-20y-2026-12-21.md`, `y20.py`)

B-LINE extended to 7,305 days from the last close: $7,074,770 on 2046-12-19; range $2,181,872 – $18,280,082 (× 10^-0.5109 to × 10^+0.4123: the lowest 10th and highest 90th percentile of the errors in the four sets below). Matched middle $6,336,018 (ran high 58%); at the trend line all bitcoin = 4.95 × above-ground gold at today's value.

| set | pairs | test dates | lengths (days) | started | outcomes | separate stretches | ran high | its own range |
|---|---|---|---|---|---|---|---|---|
| S_10 (sets the low end) | 207 | 207 | 3652 | 2013-01-06 to 2016-12-18 | 2023-01-06 to 2026-12-18 | 1.39 | 81% | $2,181,872 – $8,369,489 |
| S_dx | 664 | 310 | 1095, 1461, 1826, 2557, 3652 | 2013-01-06 to 2018-12-09 | 2016-01-06 to 2026-12-18 | 1.99 | 55% | $3,091,376 – $14,085,051 |
| S_e (sets the high end) | 738 | 363 | 730, 1095, 1461, 1826, 2557 | 2013-01-06 to 2019-12-15 | 2015-01-06 to 2026-12-15 | 2.79 | 55% | $2,607,303 – $18,280,082 |
| S_r | 513 | 300 | 1095, 1461, 1826, 2557, 3652 | 2013-01-06 to 2018-09-30 | 2016-01-06 to 2026-12-18 | 2.79 | 58% | $2,417,457 – $14,125,201 |

### Could chance produce these leads? (`random_price_test.py`, report only)

2,000 simulated prices keep bitcoin's own fading growth (the block-clock line fitted to all the data) and the real size of every daily move around that line. A fair coin flips the direction of each 30-day block of moves, so drops and rallies last, nothing pulls the price back to the line, and the four-year cycle is gone. Each one goes through the page's own weekly tests. p = the share of simulated prices that give a lead at least as large as the real one. Lead = the comparison's typical miss minus the method's, in log10.

| | 6 months | 1 year | 5 years | 10 years |
|---|---|---|---|---|
| weekly tests | 520 | 493 | 285 | 207 |
| typical miss, the page's method | ×1.314 | ×1.358 | ×1.399 | ×1.488 |
| price stays put | ×1.482 | ×1.874 | ×7.340 | ×201.836 |
| steady growth, no pull | ×1.456 | ×1.727 | ×2.176 | ×2.092 |
| p against price stays put | 0.0195 | 0.0240 | 0.2295 | 0.1785 |
| p against steady growth | 0.0015 | 0.0010 | 0.0825 | 0.1455 |
| p against price stays put, best of 8 | 0.0385 | 0.0515 | — | — |
| p against steady growth, best of 8 | 0.0040 | 0.0035 | — | — |

Steady growth = the line's own growth added to the price on the test date. Best of 8 = each simulated price also picks its best of 8 methods: the calendar and block-clock versions of the line, the pull, the echo and their average. Six of those 8 are among the nine candidates the page's own pick chose from. The best-of-8 comparison was added after the first run.

- At 6 months and 1 year the lead over steady growth is hard to get by chance (0.0040 and 0.0035 with the best-of-8 pick). Against "price stays put" it is 0.0385 and 0.0515.
- At 5 and 10 years a price with no pull at all gives leads this big fairly often (p 0.0825 and 0.1455 against steady growth, 0.2295 and 0.1785 against "price stays put"), so those records don't show a pull back to the line.
- The test is weak: when a real pull with a one-year half-life was built in, it saw it at most 9% of the time. So a high p isn't evidence against a pull.
- A good fit alone proves little. A straight line in log time fits these random prices almost as well (R² median 0.934, 5th to 95th percentile 0.683 to 0.981) as the real one (0.965).

### Growth that levels off (`growth_curves.py`, report only)

QFILABS, ["A good fit is not a law"](https://qfilabs.ai/research/a-good-fit-is-not-a-law) (December 2026), shows that a Gompertz and a logistic curve, whose growth levels off, fit the past almost as well as a power law. Both were refitted at every weekly test date on the prices known then.

| curve | length | tests | typical miss | the page's method | difference in log10 [90% interval] | tests too low |
|---|---|---|---|---|---|---|
| Gompertz | 1 year | 493 | ×1.709 | ×1.358 | +0.0998 [+0.0312, +0.2186] | 82% |
| Gompertz | 5 years | 285 | ×4.795 | ×1.399 | +0.5350 (no usable interval) | 99% |
| Gompertz | 10 years | 207 | ×78.008 | ×1.488 | +1.7196 (no usable interval) | 73% |
| Logistic | 1 year | 493 | ×1.714 | ×1.358 | +0.1010 [+0.0307, +0.2224] | 82% |
| Logistic | 5 years | 285 | ×4.851 | ×1.399 | +0.5400 (no usable interval) | 99% |
| Logistic | 10 years | 207 | ×89.962 | ×1.488 | +1.7815 (no usable interval) | 73% |
| Metcalfe | 1 year | 341 | ×20.191 | ×1.315 | +1.1862 [+0.9720, +1.4946] | 100% |
| Metcalfe | 5 years | 133 | ×44.471 | ×1.396 | +1.5032 (no usable interval) | 100% |

At 5 and 10 years the tests cover under two separate stretches, too few for a bootstrap interval.

- Refitted on the data through 2026-12-19, the curves level off at about $181,000 (Gompertz) and $174,000 (logistic). They give about $176,000 and $170,000 in 20 years, against $7,074,770 on the page's 20-year trend line. The fits are loosely pinned: an independent refit of the Gompertz curve levelled off between $184,000 and $193,000.
- They forecast far too low in past tests. They remain the clearest way the 5-, 10- and 20-year figures could be far too high.
- Metcalfe row: `zoo/untestable.json` says the Metcalfe part of Wheatley, Sornette and others is "not stated". It is stated: ln(market cap) = 1.51 + 1.69 ln(active addresses) ([paper](https://doi.org/10.1098/rsos.180538)). Scored on test dates after its publication (2019-06-05), with addresses held flat, its typical miss is ×20.191 at 1 year and ×44.471 at 5 years.
- All three were scored here after the first run. The Gompertz curve and this Metcalfe formula aren't among the 56 tested or the 128 listed on the page; the paper behind the formula is listed as untestable (LPPLS_SORNETTE). The logistic curve is the formula the first run scored as LOGGROWTH_GENERIC, fitted here with other fitting steps, so its figures differ a little.

### The 100-week average cycle map (`ema100_test.py`, report only)

PlanC's [cycle map](https://x.com/TheRealPlanC/status/2135139616042709447) (December 21, 2026) tracks cycle lows with a 100-week exponential average, a line 50% below it and a progress gauge. It states no price forecast. So the average was tested as an anchor and as a signal, and the gauge as a signal, with the rules this project uses for every average and indicator. The rules were written before scoring, but not registered here first. It isn't among the 56 tested or the 128 listed on the page.

| length | tests | the page's method | average as anchor | average as signal | gauge as signal (tests; the page's method on them) |
|---|---|---|---|---|---|
| 1 day | 545 | 0.0587 | 0.3323 (clearly worse) | 0.0587 (lower) | 0.0569 (lower; 393; 0.0571) |
| 1 week | 544 | 0.1480 | 0.3662 (clearly worse) | 0.1510 (tied) | 0.1361 (tied; 391; 0.1349) |
| 1 month | 541 | 0.3408 | 0.5175 (clearly worse) | 0.3965 (clearly worse) | 0.3535 (clearly worse; 381; 0.2984) |
| 3 months | 533 | 0.6230 | 0.8996 (clearly worse) | 0.7870 (clearly worse) | 0.7671 (clearly worse; 356; 0.5299) |
| 6 months | 520 | ×1.31 | ×1.72 (clearly worse) | ×1.33 (tied) | ×1.29 (tied; 371; ×1.27) |
| 1 year | 493 | ×1.36 | ×2.49 (clearly worse) | ×1.39 (tied) | ×1.35 (tied; 318; ×1.32) |

1 day to 3 months: 80% interval score. 6 months and 1 year: typical miss. Lower is better.

- As an anchor it did clearly worse at every length. From 1 week on, no version scored lower than the page's method. At 1 day the signal versions scored lower by less than 0.0003, and every interval includes zero.
- The rebuild matches 14 averages printed in the source's video to within 0.1%, and its depth at all four lows (51.9%, 44.9%, 48.3% and 44.5% below).
- 100 weeks isn't special. Of 90 exponential averages from 30 to 208 weeks, it ranks 14th for the steadiest depth, and every length from 82 to 150 weeks is within one point of the best. Four lows can't separate them.
- The gauge in the source uses the average length of all three finished cycles, also on dates when they hadn't finished. The version scored here uses only cycles finished by each date.
- On 2026-12-19 the average was $76,100, the line 50% below it $38,000, and the price 38% below the average.

### How long past bear markets stayed below the realized price (report only; `build_params.py` rule 12)

Realized price = PriceUSD ÷ CapMVRVCur. Below-days less than 365 days apart are one episode; a bear = a finished episode with at least 30 below-days. Price multiples run from each bear's 16th below-day (today's count), 90, 180, 365 days later.

| bear | first day below | last day below | days below | lowest price ÷ realized price (date) | days to that low | ×price +90 d | ×price +180 d | ×price +365 d | longest gap inside |
|---|---|---|---|---|---|---|---|---|---|
| 2011–12 | 2011-09-09 | 2012-04-08 | 152 | 0.387 (2011-10-19) | 40 | ×0.74 | ×0.88 | ×2.27 | 42 d (then 38 days from 2012-02-14) |
| 2014–15 | 2014-10-04 | 2015-10-22 | 304 | 0.564 (2015-01-14) | 102 | ×0.77 | ×0.77 | ×1.43 | 43 d (then 294 days from 2014-12-17) |
| 2018–20 | 2018-11-19 | 2020-03-18 | 140 | 0.690 (2018-12-15) | 26 | ×0.95 | ×2.25 | ×1.85 | 346 d (then 6 days from 2020-03-12) |
| 2022–23 | 2022-06-13 | 2023-01-12 | 179 | 0.754 (2022-11-09) | 149 | ×0.95 | ×0.83 | ×1.49 | 24 d (then 142 days from 2022-08-19) |
| now (data end 2026-12-19) | 2026-12-04 | 2026-12-19 | 16 so far | 0.827 (2026-12-05) | — | — | — | — | price ÷ realized price on 2026-12-19: 0.946 |

Shorter finished episodes (under the bear minimum): none.

<!-- tables:end -->

Not investment advice. Past results don't promise future returns.
