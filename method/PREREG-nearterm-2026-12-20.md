# PREREG — near-term ranges (7 / 30 / 90 days) · frozen 2026-12-20, before any result

> Public copy of a specification frozen on 2026-12-20, before any result. Edited only to remove people's names, the names
> of AI tools and references to private files (each replaced by a short description). The method, rules, controls and
> the labelled later addenda are unchanged. The live page later showed 1 day to 10 years, plus a 20-year row under its own
> specification frozen on 2026-12-21 (PREREG-20y-2026-12-21.md), which supersedes any 20-year wording below.

Goal (2026-12-20): the best-tested forecaster for near-term ranges, better than Bitbo's Cycle Repeat Chart. A plan review the same day: beating Cycle Repeat is a strawman; the real bar is a random walk with a volatility-scaled band. So the bar here is the random walk, and Cycle Repeat is a courtesy row.

Data: `data/coinmetrics-btc-2026-12-19.json`. Every forecast, band and quantile uses data ≤ origin only.

## Origins, horizons
- h ∈ {7, 30, 90} days. Scored origins: weekly grid `range(idx(2016-07-10), TN, 7)`, matured (t+h ≤ TN).
- Windows reported: W16 (origins ≥ 2016-07-10) · W19 (≥ 2019-01-06) · W22 (≥ 2022-01-02).
- Named live case LIVE: every DAILY origin from 2026-10-01 whose outcome matures by 2026-12-19 (the bear stretch an earlier forecaster missed, incl. the −15.7% week to Nov 14). Reported separately; never selects.

## Models (frozen; no parameter sweeps)
σ_t = EWMA of daily log10 returns, λ = 0.94 (RiskMetrics daily default, chosen a priori), seeded with the variance of the first 30 daily returns. Vol-scaled band: point + σ_t·√h·[q10(z), q90(z)], z_u = (y_{u+h} − point_u)/(σ_u·√h) over every DAILY origin u from 2011-01-01 with u+h ≤ t. Percentile index floor(p·(N−1)) on the sorted pool.
- **N0 RW-VOL (primary bar):** point = today's price; vol-scaled band.
- N3 RW-PLAIN: point = today's price; band = q10/q90 of past h-day log returns (same pool rule), no vol scaling.
- N4 ENS-VOL: point = the earlier default ENSEMBLE (mean of trend pull and damped echo, calendar OLS) at h; vol-scaled band on its own errors.
- N6 PULL-VOL: point = trend pull (core.f_revert) at h; vol-scaled band on its own errors.
- N1 CYCLE REPEAT (courtesy): point = core.f_bitbo at h; band = q10/q90 of its own h-day errors over daily origins u ≤ t−h.
- N2 FIXED BAND (courtesy): ENSEMBLE point with the earlier default's fixed band (error percentiles from a full-history backtest, at 90 d, × sqrt(h/90) below 90 d). Uses full-sample bands, so it is flattered; reported as is.

## Scores
- Primary: mean 80% Winkler interval score in log10, (U−L) + 10·[(L−y)⁺ + (y−U)⁺].
- Also: coverage, median width (10^(U−L)), mean pinball loss at q10/q50/q90 (q50 = point for N1/N2, band centre in log otherwise), point median miss (10^median|err|).
- Bootstrap: moving-block over the weekly origins, 2,000 draws, seed 20261220; block = 13 weeks for h = 7 and 30, 26 weeks for h = 90 (≥ horizon).

## Decision rules
1. Shipped model per horizon = N0, unless N3, N4 or N6 has a lower mean interval score on W16 with the 90% bootstrap CI of the difference excluding 0 (simplest wins ties).
2. Calibration gate: the shipped model's W16 coverage within 75–85% at each horizon; else report "not calibrated" with the number.
3. Beats Cycle Repeat: shipped model's mean interval score below N1's at each horizon with the CI excluding 0. Report the same against N2.
4. Report coverage of the shipped model split by: drawdown state at origin (price ≥ 0.8 × trailing 365-day high vs below), MVRV < 1 vs ≥ 1 at origin, and LIVE.

## Controls (each must be able to fail)
- N1 point errors reproduce the stored Cycle Repeat errors of an earlier backtest at 90 d on the shared origins (report max |diff|; the newer data file may differ in the last digits only; not in this repository, so the public script prints SKIPPED).
- Look-ahead: every model's interval from data truncated at 2016-07-10, 2018-12-16, 2020-05-10, 2022-06-19, 2024-09-29 equals the full-data interval (max diff 0); an injected leak (z pool including u+h > t) makes this check fail.
- Scorer: a band with L and U swapped must score worse than the correct band on the same origins.

## Outputs
`test_nearterm.py` · `data/RESULTS-nearterm-2026-12-20.md` · `data/nearterm/results.json` · `data/params-nearterm.json` = {shipped model per horizon, λ, z quantiles (q10/q50/q90) from the full pool to the data end, data end date} for the live page.

## ADDENDUM — written 2026-12-20 AFTER the first results (post-hoc; labelled so everywhere)
Why: N2 beat the shipped N0 at 30 and 90 d, but N2's band uses full-sample percentiles (look-ahead), and the shipped bands lean upward (z pool from 2011 carries that era's drift; LIVE 30 d coverage 20%, all misses below).
- **N2-WF:** ENSEMBLE point; band = q10/q90 of ENSEMBLE's own h-day errors over daily origins u with u+h ≤ t (pool from 2014-01-06, as N1), × nothing else. The fair version of the fixed band.
- **N0-P16 (sensitivity only):** N0 with the z pool starting 2016-07-10 instead of 2011-01-01.
- Same scores, windows, LIVE and bootstrap as above. Selection: the frozen rule 1 stands for the shipped model. N2-WF replaces it at a horizon only if its W16 mean score is lower with the 90% CI excluding 0 AND its W16 coverage is 75–85%. N0-P16 never selects; it is reported for the next spec.

## ADDENDUM 2 — written 2026-12-20, horizon added later (the list: 1 day, 1 week, 1 month, 3 months, 6 months, 1 year, 5 years, 10 years)
- Add h = 1 day: every model above (N0, N3, N4, N6, N1, N2, and the ADDENDUM's N2-WF, N0-P16), same weekly origins, windows, LIVE, scores and decision rules; bootstrap block 13 weeks. N2 at 1 day = the 90-day band × sqrt(1/90), as the fixed band is drawn.
