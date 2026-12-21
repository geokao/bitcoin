"""PI_CYCLE — Pi Cycle Top indicator as a continuous ratio, under the generic B-signal rule.
Formula (rebuilt from a secondary description, 2026-12-21; the source page was not opened, so the URL and wording are unverified: source_verified=False): top signal when SMA111(P) >= 2 x SMA350(P).
Source: P. Swift (April 2019), https://charts.bitbo.io/pi-cycle-top/
Implementation: x = log10(SMA111 / (2 x SMA350)); the published crossing is x >= 0. The continuous ratio is used because the
B-signal rule clamps x to its past 1st-99th percentile, which would erase a rare 0/1 event.
Rule (PROTOCOL § 5 B-signal, in common.b_signal): forecast = shipped_t + b (x_t - mean x), b = OLS slope of the shipped model's past
h-day errors on x over u + h <= t (>= 365 pairs), x clamped to its past 1st-99th percentile; h <= 365 only.
This file defines only the signal x (daily, data usable by each day). Batch 2."""
import math
import numpy as np
import common as C

META = dict(id="PI_CYCLE", name="Pi Cycle Top ratio (log)", author="P. Swift",
            source="https://charts.bitbo.io/pi-cycle-top/", family="B", rule="B-signal", kin="MA_CROSS", ours=[], published="2026-12-21", needs=["PriceUSD"], pool_grid="daily",
            status="implemented", check=None, check_none_reason="family B: rule ours, shown only", source_verified=False)


def signal(D):
    return np.log10(C.sma(D.P, 111) / (2.0 * C.sma(D.P, 350)))
