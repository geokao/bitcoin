"""MVRV_Z — MVRV Z-score, under the generic B-signal rule (a correction of the shipped model).
Formula (as the source states it): Z = (MarketCap - RealizedCap) / stdev(MarketCap over all days <= i), RealizedCap = MarketCap / MVRV (defined after 30 days).
Source: https://charts.bitbo.io/mvrv-z-score/
Rule (PROTOCOL § 5 B-signal, in common.b_signal): forecast = shipped_t + b (x_t - mean x), b = OLS slope of the shipped model's past
h-day errors on x over u + h <= t (>= 365 pairs), x clamped to its past 1st-99th percentile; h <= 365 only.
This file defines only the signal x (daily, data usable by each day)."""
import math
import numpy as np
import common as C

META = dict(id="MVRV_Z", name="MVRV Z-score", author="M. Mahmudov & D. Puell", source="https://charts.bitbo.io/mvrv-z-score/", family="B", rule="B-signal", kin="MVRV", ours=[],
            published="2026-12-21", needs=["PriceUSD", "CapMVRVCur", "CapMrktCurUSD", "IssTotNtv", "HashRate", "FearGreed", "M2SL"],
            pool_grid="daily", status="implemented", check=None, check_none_reason="family B: rule ours, shown only")


def signal(D):
    mc = D.series("CapMrktCurUSD"); N = len(D.days)
    MC = [None if not np.isfinite(v) else float(v) for v in mc]
    raw = D.D.mvrv
    # running mean and variance of market cap over all days <= i; raw = the Coin Metrics MVRV values
    x2 = [None] * N; s1 = s2 = 0.0; k = 0
    for i in range(N):
        if MC[i] is None: continue
        k += 1; s1 += MC[i]; s2 += MC[i] ** 2
        m = raw[i]
        if m and k > 30:
            sd = math.sqrt(max(1e-9, s2 / k - (s1 / k) ** 2)); x2[i] = (MC[i] - MC[i] / m) / sd
    return np.array([np.nan if v is None else v for v in x2], float)
