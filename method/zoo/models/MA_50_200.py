"""MA_50_200 — 50/200-day moving-average cross (golden / death cross) as a continuous ratio, under the generic B-signal rule.
Formula (as the source states it): a golden cross occurs when the 50-day simple moving average crosses the 200-day simple moving average
from below; a death cross is the opposite.
Source: https://en.wikipedia.org/wiki/Moving_average_crossover
Implementation: x = log10(SMA50 / SMA200); the published crosses are x crossing 0. Continuous ratio for the same reason as PI_CYCLE.
Rule (PROTOCOL § 5 B-signal, in common.b_signal): forecast = shipped_t + b (x_t - mean x), b = OLS slope of the shipped model's past
h-day errors on x over u + h <= t (>= 365 pairs), x clamped to its past 1st-99th percentile; h <= 365 only.
This file defines only the signal x (daily, data usable by each day). Batch 3."""
import math
import numpy as np
import common as C

META = dict(id="MA_50_200", name="50/200-day MA ratio (log)", author="technical-analysis convention",
            source="https://en.wikipedia.org/wiki/Moving_average_crossover", family="B", rule="B-signal", kin="TECHNICAL", ours=[],
            published="2026-12-21", needs=["PriceUSD"], pool_grid="daily", status="implemented", check=None,
            check_none_reason="family B: rule ours, shown only")


def signal(D):
    return np.log10(C.sma(D.P, 50) / C.sma(D.P, 200))
