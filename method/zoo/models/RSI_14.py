"""RSI_14 — RSI-14, under the generic B-signal rule (a correction of the shipped model).
Formula (as the source states it): RSI = 100 - 100/(1 + RS), RS = Wilder-smoothed mean gain / mean loss of daily closes over 14 days (seeded by the simple mean).
Source: https://en.wikipedia.org/wiki/Relative_strength_index
Rule (PROTOCOL § 5 B-signal, in common.b_signal): forecast = shipped_t + b (x_t - mean x), b = OLS slope of the shipped model's past
h-day errors on x over u + h <= t (>= 365 pairs), x clamped to its past 1st-99th percentile; h <= 365 only.
This file defines only the signal x (daily, data usable by each day)."""
import math
import numpy as np
import common as C

META = dict(id="RSI_14", name="RSI-14", author="J. W. Wilder (1978)", source="https://en.wikipedia.org/wiki/Relative_strength_index", family="B", rule="B-signal", kin="TECHNICAL", ours=[],
            published="2026-12-21", needs=["PriceUSD", "CapMVRVCur", "CapMrktCurUSD", "IssTotNtv", "HashRate", "FearGreed", "M2SL"],
            pool_grid="daily", status="implemented", check=None, check_none_reason="family B: rule ours, shown only")


def signal(D):
    P = D.P; out = np.full(len(P), np.nan); n = 14
    ch = np.diff(P)
    if len(ch) < n: return out
    g = np.where(ch > 0, ch, 0.0); l = np.where(ch < 0, -ch, 0.0)
    ag = g[:n].mean(); al = l[:n].mean()
    out[n] = 100.0 - 100.0 / (1.0 + ag / al) if al > 0 else 100.0
    for i in range(n, len(ch)):
        ag = (ag * (n - 1) + g[i]) / n; al = (al * (n - 1) + l[i]) / n
        out[i + 1] = 100.0 - 100.0 / (1.0 + ag / al) if al > 0 else 100.0
    return out
