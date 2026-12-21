"""MACD_12_26_9 — MACD(12,26,9) divergence series, under the generic B-signal rule (a correction of the shipped model).
Formula (as the source states it): the MACD series is a fast EMA minus a slow EMA of the closing price; the average (signal) series is an
EMA of the MACD series; the divergence series is the difference between the two; most common parameters 12, 26 and 9 days.
Source: https://en.wikipedia.org/wiki/MACD (G. Appel; divergence series named by T. Aspray)
Implementation: M = (EMA12 - EMA26) / EMA26 (the MACD series divided by the slow EMA, because the price spans five orders of magnitude
and a dollar MACD would be dominated by recent years); x = M - EMA9(M), so x > 0 is the usual bullish signal-line cross.
EMA weight 2/(n+1), started at the first value (causal); the first 33 days are blank (warm-up).
Rule (PROTOCOL § 5 B-signal, in common.b_signal): forecast = shipped_t + b (x_t - mean x), b = OLS slope of the shipped model's past
h-day errors on x over u + h <= t (>= 365 pairs), x clamped to its past 1st-99th percentile; h <= 365 only.
This file defines only the signal x (daily, data usable by each day). Batch 3."""
import math
import numpy as np
import common as C

META = dict(id="MACD_12_26_9", name="MACD(12,26,9) divergence (scaled by EMA26)", author="G. Appel (1979); T. Aspray",
            source="https://en.wikipedia.org/wiki/MACD", family="B", rule="B-signal", kin="TECHNICAL", ours=[], published="2026-12-21",
            needs=["PriceUSD"], pool_grid="daily", status="implemented", check=None, check_none_reason="family B: rule ours, shown only")


def ema(x, n):
    a = 2.0 / (n + 1.0); out = np.empty(len(x)); e = float(x[0])
    for i, v in enumerate(x):
        e = e + a * (float(v) - e) if i else e; out[i] = e
    return out


def signal(D):
    e26 = ema(D.P, 26); m = (ema(D.P, 12) - e26) / e26
    out = m - ema(m, 9)
    out[:33] = np.nan                                      # EMAs not yet warmed up (26 + 9 - 2 days)
    return out
