# Challenge the forecaster: the model zoo

**Version 1.3 · Last updated December 23, 2026**

This folder tests rival bitcoin price models against the forecaster on the live page, at every length the page shows (1 day to 10 years). The scoring rules are in `PROTOCOL.md`, frozen before any rival was scored. The bar a challenger has to pass is in `../CHALLENGE-RULES.md` (version 1.2, from December 21, 2026). One harness, `run.py`, applies the same rules to every model.

## Submit a model

Open an issue at https://github.com/geokao/bitcoin/issues/new with the title `Challenge: <model name>`. Include:

1. **The formula**, written the way its source states it (coefficients, inputs, and how it projects forward).
2. **Its public source**: a link anyone can open.
3. **One figure the source itself published**, with its date or data end: a fitted coefficient, a fair value on a stated day, or a projected date. The harness refits the model to that date and must reproduce the figure within a stated tolerance. Without such a figure the model is shown as an unverified reimplementation and never counts.

What happens next:

1. The model is rebuilt from the formula as one file, `models/<ID>.py`. Nobody downloads or runs the submitter's code.
2. It gets a registration line in `registered.jsonl` (its file's sha256 and the harness's), pushed here before it is scored.
3. It is scored on the next run, and its rows appear in `RESULTS.md`.

Entries marked `source_verified=False` in their file were rebuilt from a secondary description of the model, not from its source. Corrections are welcome: open a `Challenge:` issue with the source's own formula and one figure it published.

Free data only: Coin Metrics community metrics, the alternative.me Fear & Greed index, FRED, blockchain.info's estimated transaction volume, and Deribit's DVOL. DVOL can be scored here, but its data terms don't allow a public page to show a forecast made from it, so a model that needs it can't replace the page's method. A model that needs paid or unpublished data is listed as untestable, with the reason.

## Run it yourself

Requirements: Python 3.9+ with numpy and scipy. From the `method/` folder:

```
python3 get_data.py --end 2026-12-19      # main data file; run.py stops unless its sha256 is 56c4341b...ff609
python3 test_nearterm.py                  # stored results the shipped rows must reproduce (1 day .. 3 months)
python3 test_horizons.py                  # the same for 6 months .. 10 years
python3 -I zoo/fetch_extra.py             # extra free series, cut at 2026-12-19, into zoo/data/
python3 zoo/run.py --phase1               # every control (about 10 minutes on 8 cores the first time; fits are cached)
python3 zoo/run.py                        # score every registered model (about 1 minute once the cache is warm)
python3 zoo/page_counts.py                # add the page counts and the 2019 and 2022 windows to RESULTS.md
python3 zoo/pass3_sensitivity.py          # three variants of the newest models, shown and never counted
python3 zoo/run.py --only <ID>            # score one registered model against the shipped model at every length
```

`--only` rewrites `results.json` and `RESULTS.md` with that one model. Run the full `run.py` (then `page_counts.py`) to bring back the full tables; only the new model is computed, because every other model's forecasts are cached.

`run.py` refuses to score a model unless it has a registration line for its current file and the current harness. To try your own model locally, add `models/<ID>.py` and run `python3 zoo/run.py --register <ID>` first. That line exists only on your machine. A result counts here only when its registration line was pushed to this repository before the scoring run. Every run checks its controls first and stops before any score if one of them fails (Amendment A3).

FRED blocked automated downloads on 2026-12-21. `fetch_extra.py` tries FRED first, then uses `data/fred-m2sl.csv`, the same public M2SL series downloaded on 2026-11-08. Only the M2 signal uses it, and that signal never counts.

blockchain.info's volume series ran 15 days behind when it was first fetched on 2026-12-23. `fetch_extra.py` stops it at 2026-12-08, the newest day it had then, so a later copy covers the same days. Only NVT_SIGNAL uses it, and that signal never counts.

## The three bins

Each rival is compared with the shipped model at each length, on the forecast dates both have. The score is the 80% interval score at 1 to 90 days and the median miss (in log10) at 6 months and beyond. A moving-block bootstrap gives a 90% interval for the difference, rival minus shipped.

At 1 to 90 days every model gets the same range rule, even one that publishes a range of its own (EUTHYMIA, SANTOSTASI_QUANTILE_GH). DVOL and GARCH_11_T are the exceptions: what they forecast is the range itself, so their own ranges are scored (`PROTOCOL.md` § 5 and Amendment A3).

- **Clearly worse**: the whole interval is above zero, so the rival scores worse.
- **Tied**: the interval includes zero.
- **Lower**: the rival's score is lower than the shipped model's. It is named on the page whatever its interval says.

A lower score alone does not change the shipped model. A challenger replaces it at a length from 1 day to 1 year when it passes all seven rules in `../CHALLENGE-RULES.md`. After `run.py`, `python3 challenge_gate.py <ID>` (in `method/`) checks the score, luck, lasting and range rules. The first run used the bar in `PROTOCOL.md` § 7.1, and its results stand as published.

Since December 21, 2026 the page uses a new method at 1 month and 3 months (`../UPDATE-2026-12-21.md`). `RESULTS.md` and `run.py` still compare with the first method there. `near_update.py` and `challenge_gate.py` compare with the new one.

## What counts, and why

The page prints how many models and distinct ideas ("kin") ended up clearly worse at each length, next to the full list. These are left out of the counts:

- **Parts of the shipped model.** A model cannot count as a rival where it is a component of the forecast it is compared with.
- **Fixed published coefficients (A-fixed).** They are scored only on dates after publication and shown, never counted. Our own method was chosen in 2026 with hindsight, and a formula frozen years earlier has no such advantage, so the comparison would not be fair.
- **Indicators (family B).** An anchor line such as realized price, or a signal used to correct the shipped forecast, follows a rule this project wrote. They are shown, not counted.
- **Regime rules (R).** Their outcomes were known before the test was written, so they are report-only.
- **Unverified reimplementations**: any model whose published figure was not reproduced (so far GARCH_11_T), or that has no published figure to reproduce.

Counted: walk-forward refits of a published formula (A-wf) whose check passes, and the implied-volatility rule (C) at 1 to 90 days. Several variants of one idea (for example, power laws in calendar time) are one kin, so near-copies of one idea add models to the count but only one kin.

**No decisions at 5 and 10 years.** A decision needs at least eight independent outcomes. The test windows hold about one non-overlapping 5-year outcome and less than one 10-year outcome. Those rows are shown, and the shipped model stays.

**Report-only extras.** `RESULTS.md` also lists what each A-family model says for 20 years after the data end. Nothing is tested at that length.

## Data

The Coin Metrics Community Network Data is licensed CC BY-NC 4.0 (https://coinmetrics.io/community-network-data/). It is not stored in this repository: `get_data.py` and `fetch_extra.py` fetch your own copy. The code here is CC0.
