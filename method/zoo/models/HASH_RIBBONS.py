"""HASH_RIBBONS — Hash Ribbons ratio, under the generic B-signal rule (a correction of the shipped model).
Formula (as the source states it): 30-day vs 60-day moving average of hashrate; x = log10(SMA30 / SMA60) on the forward-filled series from 2009-01-09.
Source: https://charts.bitbo.io/hash-ribbons/
Rule (PROTOCOL § 5 B-signal, in common.b_signal): forecast = shipped_t + b (x_t - mean x), b = OLS slope of the shipped model's past
h-day errors on x over u + h <= t (>= 365 pairs), x clamped to its past 1st-99th percentile; h <= 365 only.
This file defines only the signal x (daily, data usable by each day)."""
import math
import numpy as np
import common as C

META = dict(id="HASH_RIBBONS", name="Hash Ribbons ratio", author="C. Edwards", source="https://charts.bitbo.io/hash-ribbons/", family="B", rule="B-signal", kin="HASHRATE", ours=[],
            published="2026-12-21", needs=["PriceUSD", "CapMVRVCur", "CapMrktCurUSD", "IssTotNtv", "HashRate", "FearGreed", "M2SL"],
            pool_grid="daily", status="implemented", check=None, check_none_reason="family B: rule ours, shown only")


def signal(D):
    hd, hv = C.full_daily(D, "HashRate")
    s30, s60 = C.sma(hv, 30), C.sma(hv, 60)
    return C.on_days(D, hd, np.log10(s30 / s60))
