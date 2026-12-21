"""BOLLINGER_PB — Bollinger %b (20 days, 2 standard deviations), under the generic B-signal rule (a correction of the shipped model).
Formula (as the source states it): bands = MA +/- K sigma, an N-period moving average and N-period standard deviation, typical N = 20 days
and K = 2, simple moving average by default; %b = (last - lowerBB) / (upperBB - lowerBB).
Source: https://en.wikipedia.org/wiki/Bollinger_Bands (J. Bollinger)
Implementation: x = %b on daily closes; sigma = standard deviation of the same 20 closes, population form (divide by 20). The source does
not say which form; the sample form only rescales (%b - 0.5) by a constant, which cannot change a B-signal forecast (the rule is invariant
to a linear rescaling of x).
Rule (PROTOCOL § 5 B-signal, in common.b_signal): forecast = shipped_t + b (x_t - mean x), b = OLS slope of the shipped model's past
h-day errors on x over u + h <= t (>= 365 pairs), x clamped to its past 1st-99th percentile; h <= 365 only.
This file defines only the signal x (daily, data usable by each day). Batch 3."""
import math
import numpy as np
import common as C

META = dict(id="BOLLINGER_PB", name="Bollinger %b (20, 2)", author="J. Bollinger", source="https://en.wikipedia.org/wiki/Bollinger_Bands",
            family="B", rule="B-signal", kin="TECHNICAL", ours=[], published="2026-12-21", needs=["PriceUSD"], pool_grid="daily",
            status="implemented", check=None, check_none_reason="family B: rule ours, shown only")

N, K = 20, 2.0


def signal(D):
    P = np.asarray(D.P, float); ma = C.sma(P, N); sd = np.full(len(P), np.nan)
    if len(P) >= N: sd[N - 1:] = np.lib.stride_tricks.sliding_window_view(P, N).std(axis=1)   # population form, window by window
    with np.errstate(divide="ignore", invalid="ignore"):
        out = (P - (ma - K * sd)) / (2.0 * K * sd)
    out[~np.isfinite(out)] = np.nan
    return out
