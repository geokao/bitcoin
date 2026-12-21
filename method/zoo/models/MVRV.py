"""MVRV — log MVRV, under the generic B-signal rule (a correction of the shipped model).
Formula (as the source states it): x = log10 CapMVRVCur (market value / realized value).
Source: https://coinmetrics.io/
Rule (PROTOCOL § 5 B-signal, in common.b_signal): forecast = shipped_t + b (x_t - mean x), b = OLS slope of the shipped model's past
h-day errors on x over u + h <= t (>= 365 pairs), x clamped to its past 1st-99th percentile; h <= 365 only.
This file defines only the signal x (daily, data usable by each day)."""
import math
import numpy as np
import common as C

META = dict(id="MVRV", name="log MVRV", author="Coin Metrics", source="https://coinmetrics.io/", family="B", rule="B-signal", kin="MVRV", ours=[],
            published="2026-12-21", needs=["PriceUSD", "CapMVRVCur", "CapMrktCurUSD", "IssTotNtv", "HashRate", "FearGreed", "M2SL"],
            pool_grid="daily", status="implemented", check=None, check_none_reason="family B: rule ours, shown only")


def signal(D):
    return np.log10(D.mvrv)
