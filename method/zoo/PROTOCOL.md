# PROTOCOL — the standing rival-model test · v1.0 · frozen 2026-12-21 09:20 CST, before any zoo result

One harness, one registry, every length the live page shows. This REPLACES per-round pre-registration files (like method/PREREG-nearterm-2026-12-20.md) for rival models: after this freeze a new model needs only a registry entry + `run.py --register ID`; no new spec, no new script, no new review. A protocol change = a dated amendment at the foot of this file + a re-run of every registered model. Reviewed once before freezing (an AI reviewer, 2026-12-21: 15 findings, all folded in below). Amendments A1, A2 and A3 (foot of this file) apply throughout.

## 0. The asks (the owner, 2026-12-21, verbatim)
1. "1 month and 3 months always seem to be the same number so it seems to invalidate the model. the top says it beats 3 published models. are we only winning against 3 models or didn't we take into account dozens? if not, we should take into account more models. for example, what can we learn from the patterns of Realized Price … and the Actual / Real (MVRV)? for example it says we are 18 days below realized price while previous bear markets were: 179, 140, 303, 122."
2. "let the fine print at the bottom of the page be comprehensive enough that another LLM can reproduce this model and improve on it, and tell the other llm (or human) where to comment to share improvements (our github page about this model)"
3. "please make it a more token-efficient process to test the 30+ models going forward."

## 1. Known before freezing (so not blind)
- 1/30/90 d ship RW_VOL: point = today's price (method/PREREG-nearterm-2026-12-20.md, rule 1). Both middles are today's price; the ranges differ (z median 0.155 at 30 d, 0.321 at 90 d).
- ~30 outside ideas were tested Nov–Dec against the old calendar ENSEMBLE, almost all at 180 d+; none adopted. MVRV as an input lost 3 times at 180 d–2 y. Never tested: MVRV at 1–90 d, or as a regime switch.
- Shipped B_ENS was chosen as the minimum of 9 on the same W16 origins it is scored on (winner's curse); its CI vs C_ENS at 365 d includes 0 ([-0.037, +0.001]).
- Realized price (PriceUSD ÷ CapMVRVCur). Counting rule: total days with CapMVRVCur < 1 inside one bear (spells less than 120 days apart joined), Coin Metrics community data. 2011–12: 152 (114 + 38) · 2014–15: 304 (10 + 294) · 2018–19: 134 · 2022–23: 179 (+ 6 days Mar 2020) · current: from 2026-12-04, 16 days to 12-19, 17 to 12-20. Bitbo prints 122 · 303 · 140 · 179 · 18 (its own realized-cap source). From each bear's 18th day below: 365 d later ×2.51 / ×1.33 / ×2.15 / ×1.58; 90 d ×0.81 / ×0.80 / ×1.10 / ×1.01; 180 d ×0.93 / ×0.77 / ×2.18 / ×0.86. Today's shipped 1-year point is ×3.02. Because these outcomes are known, regime candidates are REPORT-ONLY (§ 5 R).

## 2. Data (amended: A1 (b), (c); A3 (c))
- `data/coinmetrics-btc-2026-12-19.json` (sha256 56c4341b…ff609; the file both frozen tests used) + `zoo/data/extra-2026-12-21.json` (extra free series, truncated ≤ 2026-12-19). Every series has `avail_lag_days` (Coin Metrics 0; FRED M2: usable from the 1st of the second following month; alternative.me 0; Deribit 0); the harness applies it, so an origin sees only values published by then.
- Untestable on free data (listed, never scored): CVDD, terminal and balanced price (coin-days destroyed), NVT on adjusted volume, ETF flows (from 2024), futures basis and option densities history, paid composites, deep nets with single splits, rules whose formula is not public. One-shot dated calls (family D) are listed only; the harness never scores them.
- ⛔ Rivals are reimplemented from their published description. Never download, clone or run anyone's code (outside submissions included).

## 3. Lengths, origins, windows
h ∈ {1, 7, 30, 90, 180, 365, 1826, 3652}. G16 weekly from 2016-07-10 → primary W16 for 1–1826 d; G13 weekly from 2013-01-06 → primary W13 for 3652 d. W19 (≥ 2019-01-06) and W22 (≥ 2022-01-02) always printed beside the primary where scoreable. Bootstrap block = ⌈h/7⌉ weeks (13 weeks for h ≤ 30, 26 for 90); effective blocks = matured origins in the window ÷ block length. 1826 and 3652 d have < 8 effective blocks → shown, never decided (§ 7).

## 4. Registry entry (one file per model: `zoo/models/<ID>.py`, so adding a model changes no other model's sha)
`id` · `name` · `author` · `source` (URL) · `family` A/B/C/R · `kin` (one idea = one kin; e.g. PL_CAL, PL_QUANT, PL_BLOCK, PL_DECAY, CYCLE, LPPL, S2F, NETWORK, SIGMOID, VOL) · `ours` (set of lengths where this model is a component of the shipped model there) · `published` (date of the coefficients/rule used; each later revision = its own entry, suffix _R2…) · `needs` (series) · `check` = (fit end date, published figure, tolerance) or None · module docstring = the formula as the source states it, copied in at registration · `fn(D, t, h) -> log10 point or None`, data ≤ t only. No `check` → "unverified reimplementation": shown, never counted.

## 5. Generic rules (in `zoo/run.py`; no model writes its own; one exception: A3 (b))
- **A-wf:** the published form, coefficients refit on data ≤ origin.
- **A-fixed:** earliest published coefficients, scored only on origins after `published`; shown, never counted, never shipped. Note on the page: our own selection was made in 2026.
- **B-anchor (h ≤ 365 only):** anchor A_t; r = log10(P/A); forecast = log10 A_t + g_t·h + ρ_h·(r_t − m_t), g_t = trailing-365-day log10 growth of A per day, m_t = median r over u ≤ t, ρ_h = OLS slope of (r_{u+h} − m_u) on (r_u − m_u) over u + h ≤ t, ≥ 365 pairs.
- **B-signal (h ≤ 365 only):** a correction of the shipped model at that length: forecast = shipped_t + b·(x_t − mean x), b = OLS of the shipped model's past h-day errors on x over u + h ≤ t (≥ 365 pairs), x clamped to its past 1st–99th percentile. Answers "does X improve ours".
- **C (DVOL, 1–90 d):** point = today; 80% band ± 1.2816·DVOL/100·√(h/365) in ln. From 2021-04 → W22 only.
- **R (report-only, h ≤ 365):** R1 regime range = RW point, RW_VOL band with the z pool restricted to past daily origins in the same MVRV regime (< 1 vs ≥ 1). R2 regime drift = when MVRV < 1, point = today × median h-day return over past MVRV < 1 days with u + h ≤ t, band = its q10/q90; else the shipped model. Both need a pool from ≥ 2 distinct bears, else fall back to the shipped model. Scored descriptively on MVRV < 1 origins (n = 2 bears). R2's forecasts at the data end are written to `zoo/results.json` with the date, as a forward challenger checked when they mature.
- **Bands at 1–90 d, every point model, one rule:** point + σ_t·√h·[q10, q90] of z = (y_{u+h} − point_u)/(σ_u·√h) over the model's own past daily origins u + h ≤ t (from 2011-01-01 or the model's first defined origin; nonlinear fits use a weekly grid), EWMA λ = 0.94; < 200 z → not scoreable at that length.

## 6. Scores and comparison
- 1–90 d: mean 80% Winkler interval score (log10). 180 d+: median |log10 error|. Always also point miss (×), bias, share high, coverage, n, start date, effective blocks.
- Each rival vs the shipped model on the INTERSECTION of their origins; scoreable only with ≥ 52 matured origins and ≥ 8 effective blocks.
- Moving-block bootstrap of (rival − shipped), 2,000 draws, seed 20261220, the same draws for every model at a length.
- **Three bins per (rival, length):** clearly worse (90% CI excludes 0, rival worse) · tied (CI includes 0) · lower score than shipped (named on the page, whatever its CI).

## 7. Decisions
1. The shipped model changes only at a dated data freeze, only at lengths with ≥ 8 effective blocks (1–365 d), when a candidate (A-wf, C, or a combination registered as its own entry) has a lower primary score on W16 AND the max-statistic test over every registered candidate at that length (White reality check, same draws) gives p < 0.05 AND the sign agrees on W19 AND its registration line was in the public repo before the scoring run. A range keeps a percentage label (such as "80% range") only at a length where its measured walk-forward coverage meets that label.
2. 1826 / 3652 d: "too few independent outcomes to decide"; the bins are shown, the shipped model stays.
3. **Counts for the page (per length, headline at 1 year):** distinct kin and models in "clearly worse", plus the tied and lower lists. Excluded from counts: rows with `ours` at that length (shown as "parts of ours"), A-fixed, family B, R, and unverified reimplementations. Printed beside the count: "of N listed: X scored, Y untestable (reasons)". A rival in "lower" is named in the case box.

## 8. Freeze mechanics
- `run.py --register ID` appends {id, revision, model sha, harness sha = sha256(run.py + common.py + core.py + PROTOCOL.md; core.py per A1 (d)); model sha = sha256 of that model's own file, UTC time} to `zoo/registered.jsonl` and scores nothing. Scoring refuses a model whose current (model sha, harness sha) has no earlier registration line.
- Every revision of an id is kept; RESULTS prints the revision count and each revision's scores.
- Cache key = (model sha, harness sha, data sha): a new model costs only its own run; a harness change re-runs everything.
- A shipping decision (§ 7.1) counts only if that registration line was pushed to the public repo before the run (outside witness; the working copy has no version history).

## 9. Controls (each must be able to fail; run on every full run; a failed one ends the run before any score: A3 (g))
- Shipped rows reproduce data/nearterm/results.json and data/horizons/results.json scores on the same origins (max |diff| 0).
- Look-ahead: forecasts from data truncated at 2013-06-30, 2016-07-10, 2018-12-16, 2020-05-10, 2022-06-19, 2024-09-29 equal the full-data forecasts for every model (max diff 0). One injected leak per generic rule — B-anchor m_t on the full sample · band z pool including u + h > t · B-signal OLS on all pairs · a series read without its avail lag — each must make the check fail.
- R pools: assert max(u) + h ≤ t at every origin.
- Gate can pass: a planted ORACLE candidate (point = the true y_{t+h}) must come out "lower" with p < 0.05 at every decidable length, then be dropped. A planted copy of the shipped model must come out "tied".
- A-wf entries with `check`: fit to the author's data end reproduces the published figure within tolerance.

## 10. Outputs
- `zoo/run.py` · `zoo/common.py` · `zoo/models/*.py` · `zoo/registered.jsonl` · `zoo/cache/` · `zoo/results.json` · `zoo/RESULTS.md` (generated).
- Page: at lengths where the shipped point is today's price, the headline is the range, with the line "the middle is today's price: no tested method beat 'no change' at this length". The four-bear realized-price table (n = 4, the counting rule, the Bitbo difference). Case box from § 7.3. Fine print = the full rebuild spec (data, every shipped formula and parameter, the test rules, the scores) + where to share improvements (GitHub issues) + how a submission is handled: an issue with the formula, its source and one published figure; it is reimplemented, registered and run here; anyone may run the harness on their own machine.
- Public repo `method/zoo/` = the same harness, with a CONTRIBUTING section.

## 11. Token rules
- Console: one line per NEW or CHANGED model (control pass/fail · primary score vs shipped per length · bin) + a ≤ 10-line totals block. Full tables only in RESULTS.md / results.json, which are grepped for a row, never read whole.
- `check` figures for batch 1 are found once and kept in `zoo/checks.json`; each entry's formula and source live in its docstring.
- Forecasts cached per (model, origin, h); pools for nonlinear fits on the weekly grid.

## 12. Batch 1 (register in this order; each entry's formula and source are in its file under zoo/models/)
A: C_LINE · B_LINE · CYCLE_REPEAT · PLANC_T1 · PLANC_T3 · PLANC_T4 · PLANC_PERCENTILE · SANTOSTASI_QUANTILE_GH · SANTOSTASI_PL (fixed) · DACOINMINSTER (fixed, zero-parameter) · BURGER_CORRIDOR centre (fixed, from 2019-09) · LPPL_PERRENOD M1a + M1c · BAQUERO_ORIGIN_SHIFT · LOGGROWTH_GENERIC · S2F_PLANB (wf + fixed) · S2I · RAINBOW_2014 (fixed) · METCALFE_ADDR · MONSTER_BITCOIN_COM (fixed) · MONSTER_FAIRPRICE (fixed) · MULTI_SIGMOID · HALVING_ANALOG.
B-anchor: REALIZED_PRICE · MA200W · MA4Y · MAYER (200-day MA) · GOLDEN_RATIO (350-day MA) · THERMOCAP price · DELTA_CAP price · TOP_CAP price. B-signal: MVRV (log) · MVRV_Z · PUELL · HASH_RIBBONS · FEAR_GREED · M2 · RSI-14.
C: DVOL. R: R1 · R2. Control rows: the shipped model per length.

## Amendments

### Amendment A1 (2026-12-21, before any rival was scored)
(a) **Redaction for publication.** Personal names other than public model authors, and names of AI products or vendors, are replaced in place by generic terms ("the owner", "an AI reviewer"). References to working files that are not published are replaced by the public thing they stand for (a model's own source, `zoo/checks.json`, or a file in `method/`) or by the rule itself. No rule changes.

(b) **Data.** The main file is the public `get_data.py --end 2026-12-19` output, sha256 56c4341b3c6adbd82cc6f512fa24ef920a81fb7a84961dce24e99c1d2d3ff609 (fields PriceUSD, BlkCnt, CapMVRVCur); `run.py` aborts unless the main file has this sha. The frozen tests' stored results were made on a working copy of the same data with four more fields (sha256 2708e4f7…e090); its PriceUSD, BlkCnt and CapMVRVCur equal the public file's on all 6,560 days, and the shipped rows reproduce on the public file at |diff| 0 (§ 9 control). IssTotNtv, FeeTotNtv, HashRate and CapMrktCurUSD now come from `zoo/data/extra-2026-12-21.json` (`fetch_extra.py`, the same Coin Metrics community API, lag 0, identical values), so the whole harness runs from public fetches.

(c) **M2.** FRED refused automated fetches on 2026-12-21 (HTTP 403 at fredgraph.csv; re-tested the same day). `fetch_extra.py` tries FRED first and otherwise uses `zoo/data/fred-m2sl.csv`, the FRED M2SL CSV downloaded 2026-11-08 (public data), and says so in the series' `source` field. Its last month is 2026-09, so the 2026-10 value (usable from 2026-12-01 under the month+2 lag) is missing. This affects only the M2 signal, which never counts (family B).

(d) **Harness sha.** core.py enters the harness sha with its docstrings removed (`common.code_text`), because the public copy of core.py differs from the working copy only in one scrubbed docstring. run.py, common.py and PROTOCOL.md enter byte for byte. A harness sha computed in the public repository then matches the registration lines.

(e) **Outputs and controls, no scoring-rule change.** Report-only: each A-family model's value 7,305 days after the data end (a "what other models say for 2046" listing), never scored; `zoo/untestable.json`, the untestable entries of a second search for published models (2026-12-21), for the page denominator. `zoo/checks.json` is the public copy of the batch-1 check figures, and every run compares it with the model files. One extra control: every model's forecasts on a fresh data object, with the models run in reverse order, must equal the main run's (two models sharing a data-cache key would differ). Batch 2 (models from that second search) is registered under § 4–5 unchanged; entries rebuilt from a secondary description carry `source_verified=False`.

(f) Every model is registered again under the amended harness sha, and phase 1 (§ 9 controls, no rival scored) is re-run before any scoring.

### Amendment A2 (2026-12-21, before any rival was scored)
(a) **Batch 3.** Five rows of the first search that were on no list are now placed. Rebuilt from public sources and registered under § 4–5 unchanged: EUTHYMIA (A-wf; its check is the source's own fan median, tolerance 0.05 in log10, fixed in the model file before our figure was computed) and, for the technical-oscillator row (RSI-14 was already registered), three B-signals: MACD_12_26_9, BOLLINGER_PB and MA_50_200. Listed as untestable in `zoo/untestable.json`: supply in profit and long-term-holder SOPR (both need per-coin data that the free data does not carry). Listed as the same as a registered entry: MVRV_REG → MVRV.

(b) **Source links.** Eleven Bitbo links in model files moved from `bitbo.io/chart/<name>/` (no longer served) to `charts.bitbo.io/<name>/`, each checked against the chart list Bitbo's own pages link to. No formula changed.

(c) **One more control.** `zoo/untestable.json` § `first_search` places every model of the first search in exactly one of: registered (under its own id or the ids in `as`), untestable, the same as a registered entry, a shipped baseline, or the project's own (excluded, never a rival). Every run checks each placement against the registry, the untestable list, the mapped list and the shipped rows, and runs the same check on a perturbed copy that must be flagged.

(d) Every model is registered again under the amended harness sha, and phase 1 (§ 9 controls, no rival scored) is re-run before any scoring.

### Amendment A3 (2026-12-23, before any batch-4 model was scored)
(a) **Batch 4.** Three more published ideas: GARCH_11_T (A-wf, kin GARCH), TSMOM (A-wf, kin MOMENTUM) and NVT_SIGNAL (B-signal, kin NVT). They were picked before any score of theirs was seen, and § 4–5 apply unchanged except for (b). `zoo/PREREG-2026-12-23-PASS3.md` holds the choices made for them, the data checks, three sensitivity runs and one separate test. An AI reviewer read it, the code and this amendment before the freeze (13 findings, all folded in).

(b) **A model that states its own range.** § 5 gives every point model one range rule at 1–90 days. GARCH_11_T's published form is itself a forecast distribution, so it gives its own 10th and 90th percentiles at those lengths (`band(D, t, h)` in its model file), as DVOL does. The dates, the score, the bootstrap and the controls stay the same. EUTHYMIA (its fan) and SANTOSTASI_QUANTILE_GH (its quantile bands) also publish a range. They keep the common rule: they were registered and scored under it before this amendment, and changing it now would be a choice made with their scores in view. GARCH_11_T under the common rule is one of the sensitivity runs. `common.py` refuses any other A-wf file that defines `band`; a new one needs its own amendment. One more injected leak, a range that reads one day past the origin, must make the look-ahead check fail.

(c) **Data.** `zoo/data/extra-2026-12-23.json` replaces `extra-2026-12-21.json`. It holds the same nine series, value for value, plus TxVolUSD: blockchain.info's estimated transaction volume in US dollars, daily from 2010-08-28 to 2026-12-08, `avail_lag_days` 15. On 2026-12-23 the newest value was 15 days old. That is the only delay that could be seen; past delays can't be checked, and a one-day lag is one of the sensitivity runs. A missing day keeps the last value, as in every daily series.

(d) **A failed check.** GARCH_11_T doesn't reproduce its published figure (`zoo/checks.json`; the model file says why). It stays an unverified reimplementation: shown, never counted (§ 4). The check was fixed before the file was first run and is not replaced.

(e) **Re-run.** Every model is registered again under the amended harness sha. The 57 earlier models are registered and scored first, and their rows must equal the previous run's exactly, since their data and draws are the same. Only then are the three new models registered, phase 1 is re-run with all 60, and the full run follows.

(f) **No shipping decision.** The registration lines of this batch were not in the public repository before the run, so under § 7.1 and § 8 no result here can change a shipped method. Registering these models in public later doesn't change that for the dates scored here: only test dates after 2026-12-19 could count.

(g) **A hard stop.** A run now ends before any rival is scored if a control fails: a shipped row or a stored interval isn't reproduced, a look-ahead difference is above 0, two models share a cache key, an injected leak isn't detected, an R pool reads past its date, or a planted entry lands in the wrong bin. Every run also breaks each of these controls once on a copy, and each broken copy must trip the stop. A failed published-figure check doesn't stop a run; it keeps its entry uncounted (§ 4).

(h) **Files fixed with this amendment** (sha256 before the first registration): `PREREG-2026-12-23-PASS3.md` 75a465350a4eb984723eae5d75aaee41c39fa1e44a93340aed9358ee86632af9 · `pass3_sensitivity.py` 60fb974aea4ff1943a14ef973d3c5ce15037baaca1e0d157ae06e90bca44d6fb · `dvol_blend_test.py` (beside `near_update.py`) 92914b48fd2b6b5a7c1b38195df02229d32a661ec50c89f7922b91a5506b0ec3.
