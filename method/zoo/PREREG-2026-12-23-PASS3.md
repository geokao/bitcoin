# Preregistration: three more outside models and one range blend (batch 4)

**Version 1.1 · Last updated December 23, 2026**

Frozen at 04:46 CST on 2026-12-23, before any score below was computed. Its sha256 is in Amendment A3 (h) of `PROTOCOL.md`, so every registration line fixes this text too. The test itself is `PROTOCOL.md` (version 1.0 with Amendments A1 to A3): the same weekly test dates to 2026-12-19, forecasts from data up to the test date only, the same score, the same paired block-bootstrap 90% intervals and the same luck test over the counted models. This note records only what is new.

## 1. What was already known
- The results of the 57 models registered so far. At 1 year, all 49 outside models that could be scored did worse than the page's method (B_ENS), and B_ENS had itself been picked as the best of nine on these same dates.
- DVOL alone has scored a little lower than the page's method at 1, 7, 30 and 90 days since 2022, with no interval entirely below zero. So the blend in section 5 is not a blind test: one of its two parts is known to do slightly better.
- While the three model files were being written they were run on the real data. Parameter values, ranges at eight dates, today's readings and forecasts from cut data were seen. No forecast was compared with an outcome and no score was computed.
- An AI reviewer read version 1.0 of this note, the code and the data before the freeze: 13 findings, no look-ahead, no score computed. All 13 are folded in. To size one of them the reviewer printed two versions of the momentum model's one-year forecast from 2017-12-17: $105,567 and $11,867. The version kept is the one the paper's equation 2 describes.

## 2. The three models
They were picked by name, before any score. GARCH and momentum were on neither earlier list. NVT was on the list of models that can't be tested, because free volume estimates differ from the paid ones. It is now tested on one free estimate. The paid version (NVT_PRICE) stays on that list, so NVT appears twice among the models listed. Formula, sources and every choice are in each file under `models/`.

| | GARCH_11_T | TSMOM | NVT_SIGNAL |
|---|---|---|---|
| Idea | Swings cluster, and big days are more common than a normal curve allows | A strong or weak past year carries on | Market value against the dollar value moved on chain |
| Published by | Bollerslev 1986, 1987; Katsiampa 2017 for Bitcoin | Moskowitz, Ooi and Pedersen 2012, on futures. For Bitcoin, Liu and Tsyvinski 2021 report momentum at one to four weeks (see S2) | Kalichkin 2018, after Woo 2017 |
| Form | AR(1)-GARCH(1,1) with Student-t errors, by maximum likelihood on every daily return up to the test date | Next h-day return ÷ today's volatility, regressed over past days on the past 365-day return ÷ the volatility known when those 365 days began (equation 2) | log10 of market value ÷ 90-day average transaction volume |
| Rule | A-wf: refit at every test date | A-wf: refit at every test date | B-signal: does it correct the page's forecast? |
| Range, 1 to 90 days | Its own (Amendment A3 (b)) | The common rule | The common rule |
| Lengths | 1 day to 10 years | 1 day to 5 years (223 of the 285 5-year tests; no finished test at 10 years) | 1 day to 1 year |
| Published figure to reproduce | One, and it fails: beta 0.8647 against 0.8068 ± 0.0477 | None found on Bitcoin | None (rule ours) |

- **Bounds that keep every GARCH fit usable:** alpha + beta at most 0.9999, |phi| below 0.99, degrees of freedom from 2.05 to 200, three fixed starting points, and the best of the starts and their optimised points is always taken. Simulated paths use one fixed seed. The fit sits on the 0.9999 bound at all 69 dates looked at; a bound of 0.999 or 0.999999 changes the ranges by at most 2.2%.
- **Counting:** all three are outside models with a score, so the page's outside count goes from 53 to 56, and from 49 to 52 at 1 year if all three can be scored there. None is "counted" in the sense of PROTOCOL § 7: GARCH fails its check, TSMOM has none, and NVT is family B. So the luck test's pool should not change.
- **A handicap at 1 and 3 months:** the common range rule is the one the page dropped at these two lengths on 2026-12-21, because the present method (RW_TERM) scored 10.9% and 19.3% better there with the same middle. So "clearly worse than RW_TERM" says little about momentum or NVT at 1 and 3 months. The report also gives each of them against the first method (RW_VOL), which has the same range rule.

## 3. Data
- PriceUSD and CapMrktCurUSD: Coin Metrics community data, as before.
- TxVolUSD: `https://api.blockchain.info/charts/estimated-transaction-volume-usd?timespan=all&sampled=false&format=json`, fetched once on 2026-12-23. Without `sampled=false` the server sends one day in four. The file has 5,925 daily values from 2010-08-28 to 2026-12-08, 1,938 of them before 2016, and 22 missing days.
- A volume is used from 15 days after its date. That was the age of the newest value on 2026-12-23, the only delay that could be seen. (Version 1.0 of this note used one day.)
- The nine older series are copied from the 2026-12-21 file and compared value by value.

## 4. Sensitivity runs (`pass3_sensitivity.py`)
Shown in the report, never registered, never counted, whatever they show. At 1 and 3 months each is compared with RW_VOL and with RW_TERM.
- **S1:** NVT_SIGNAL with its volume one day late instead of 15.
- **S2:** TSMOM with a 7-day look-back, near the one-to-four-week momentum Liu and Tsyvinski report.
- **S3:** GARCH_11_T with the common range rule instead of its own range.

## 5. The range blend (`dvol_blend_test.py` in the live tool's folder)
One version, no tuning. For h = 1, 7, 30 and 90 days, in log10:
- v(t) = 0.5 × the page's own daily variance + 0.5 × (DVOL ÷ 100)² ÷ (365 × ln(10)²) on a day with a DVOL value. On any other day v(t) is the page's own variance.
- The page's own variance is the EWMA (0.94) at 1 and 7 days and RW_TERM's fading variance at 30 and 90 days.
- Everything else is the page's method as it stands: its middle, the past days it uses, the minimum count and the percentile rule. Past errors are scaled with the same v(t).
- **Known limit:** before 2021-03-24 past errors can only be scaled with the page's own variance. On days with DVOL the blend's scale is a median 8.8% above the page's at 1 and 7 days, and about 3% above at 30 and 90. At 1 and 7 days only a fifth of the past errors behind the median test carry the blend's scale. So those ranges come out wider than a matched set of past errors would make them, and a loss there would not prove that DVOL adds nothing.
- It is compared with the page's method (RW_VOL at 1 day, PULL_VOL at 7, RW_TERM at 30 and 90) and with DVOL's own range on three sets of weekly tests: every date with a DVOL value (from 2021-03-28, the main one), dates from 2022-01-02 (where the rival tests score DVOL), and all dates from 2016-07-10, where the two are identical until DVOL starts.
- **Bar:** "worth promoting" at a length means that, on the dates with a DVOL value, it passes rules 3 to 6 of `CHALLENGE-RULES.md` (version 1.2), with DVOL's own range in the luck test as an earlier version, and also scores lower than DVOL's own range.
- Two rules would still stand in the way: DVOL's exchange limits its data and anything derived from it to personal use without written approval (rule 2), and nothing was registered in public first (rule 7). Registering the blend or any of the three models later doesn't cure rule 7, because their scores on these dates will be known. Only test dates after 2026-12-19 would count.
- No other weight, window or recipe is run.

## 6. What may be said afterwards
- **"A clean sweep at 1 year"** only if every outside model that can be scored at 1 year has a higher (worse) score than B_ENS on their shared dates, and so do S1 and S2. Otherwise the phrase is dropped and the model is named with its score.
- Close calls count as beaten, as they already do on the page. The report gives the split in the same breath: how many are clearly worse, how many are too close to call, that 6 of them meet the stricter counting rule of PROTOCOL § 7, that 27 are indicators run through this project's own generic rules (PROTOCOL § 5, family B), and that B_ENS was picked on these same dates.
- If one of the three scores lower than the page's method at any length, the report and the page's fine print name it at that length, with the difference and its 90% interval, whether or not it counts.
- Every other count on the page is recomputed from `results.json` and `near_update.json` by the same rules as before.
- Nothing here can change a method on the page (Amendment A3 (f)).

## 7. Order of the run, and what stops it
1. The 57 earlier models are registered and scored first, and their rows are compared with the 2026-12-21 run. One different digit stops everything.
2. Then the three new models are registered, phase 1 runs with all 60 (controls only), and the full run follows.
3. A run stops before any score if a PROTOCOL § 9 control fails or an injected leak goes unnoticed (Amendment A3 (g)). Published-figure checks are the exception. LOGGROWTH_GENERIC, S2F_PLANB and GARCH_11_T fail theirs, which keeps them uncounted (PROTOCOL § 4) and doesn't stop a run.
4. The blend test stops if a weight of 0 is not the page's method, if the blend differs from that method before DVOL starts, or if DVOL's stored rows are not reproduced.
