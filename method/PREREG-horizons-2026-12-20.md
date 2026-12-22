# PREREG — best-tested forecaster PER HORIZON (6 months → 10 years) · frozen 2026-12-20, before any result

> Public copy of a specification frozen on 2026-12-20, before any result. Edited only to remove people's names, the names
> of AI tools and references to private files (each replaced by a short description). The method, rules, controls and
> the labelled later addenda are unchanged. The live page later showed 1 day to 10 years, plus a 20-year row under its own
> specification frozen on 2026-12-21 (PREREG-20y-2026-12-21.md), which supersedes any 20-year wording below.

Goal (2026-12-20): a separate best-tested forecaster for each length of time (the next week, the next year, 20 years). The 2016+/2019+/2022+ test windows become the scorecard each winner is shown with. 7/30/90 days are decided by `PREREG-nearterm-2026-12-20.md` (ranges), not here.

Known before freezing (so not blind): from stored files, 1-year median miss — block-clock ENSEMBLE (T2/T4) beat calendar ENSEMBLE (T0) on all three windows (2016+ ×1.36 vs ×1.42); at 2 years calendar variants won (an earlier block-clock test; its functions are `test_planc_trend.py`). Long horizons: the bare block-height line was nearly unbiased at 3–10 y from 2013 origins (×1.41/×1.65/×1.42/×1.50) while the calendar line ran high (earlier tests). This test re-scores everything on one harness, one data file, common origins.

Data: `data/coinmetrics-btc-2026-12-19.json`. Every fit uses data ≤ origin only (from the first day of data).

## Horizons and origin grids
- h ∈ {180, 365, 730, 1095, 1826, 2557, 3652} days.
- G16: weekly `range(idx(2016-07-10), TN, 7)` → windows W16 (≥2016-07-10), W19 (≥2019-01-06), W22 (≥2022-01-02).
- G13: weekly from 2013-01-06 → window W13 (used for 2557 and 3652 days, where W16 has no or few matured origins).
- Primary window (selects): W16 for 180–1826 d; W13 for 2557 and 3652 d. Others reported when they hold ≥ 52 matured origins.

## Menu (frozen; a model enters a horizon only if defined on EVERY primary-window origin)
- NAIVE: today's price.
- CYCLE REPEAT: `core.f_bitbo` (only where h ≤ its replay length on all origins).
- C-LINE: calendar power-law trend at t+h (`core.f_trend`).
- C-PULL: `core.f_revert` (needs ≥ 365 residual pairs at lag h, else undefined).
- C-ENS: mean of C-PULL and the damped echo (`core.f_replay`), = the earlier default forecaster.
- C-K75: 10^(T_t + 0.75·(T_{t+h} − T_t)), T = calendar trend (the earlier default's cautious line).
- B-LINE / B-PULL / B-ENS: the same three built on OLS of log10 price vs log10 block height, future height = height_t + 144·h — exactly `test_planc_trend.py` variant T2, rule "144" (import its functions; do not re-derive).

## Selection rule
Winner per horizon = lowest median |log10 error| on the primary window, all candidates on the same origins. Within 0.004 log10 (≈1%) of the best → the simpler model wins (NAIVE < LINE < K75 < PULL < ENS; calendar and block equal).

## Reported per horizon (not used to select)
Median miss (×), bias (median signed, ×), share ran high, win rate vs the previous default at that horizon (C-ENS ≤ 2 y, C-LINE ≥ 3 y), the same on W19/W22/W13 where ≥ 52 origins, non-overlapping origin count (window span ÷ h), moving-block bootstrap 90% CI (block = ⌈h/7⌉ weeks, 2,000 draws, seed 20261220) of winner − previous default.

## Ranges per horizon
80% range = winner's point × 10th/90th percentile of its own errors on the primary window (display). Walk-forward coverage by the wf_cover rule (past matured errors only, ≥ 30) reported; the live page prints that measured coverage beside the range.

## 20 years
No 20-year outcome exists in the data. The page shows the 10-year winner extended to 20 years, labelled "beyond the tested history (longest test: 10 years)".

## Controls (each must be able to fail)
- C-ENS at 365 d reproduces the stored errors of an earlier backtest on shared origins (report max |diff|; that file used the 11-07 data; not in this repository, so the public script prints SKIPPED).
- B-ENS at 365 d reproduces the stored walk-forward output of the earlier block-clock test (key `T2|144|ens|365`) on shared origins (report max |diff|; not in this repository, SKIPPED).
- Look-ahead: forecasts from data truncated at 2013-06-30, 2016-07-10, 2018-12-16, 2020-05-10, 2022-06-19 equal full-data forecasts for every model and horizon (max diff 0); an injected leak (trend fit on all data) makes the check fail.

## Outputs
`test_horizons.py` · `data/RESULTS-horizons-2026-12-20.md` · `data/horizons/results.json` · `data/params-horizons.json` = {per horizon: winner, its band quantiles, measured coverage, scorecard rows per window} for the live page.
