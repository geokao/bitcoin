"""PI_CYCLE_BOTTOM — Pi Cycle Bottom indicator as a continuous ratio, under the generic B-signal rule.
Formula (rebuilt from a secondary description, 2026-12-21; the source page was not opened, so the URL and wording are unverified: source_verified=False): bottom signal when EMA150(P) <= 0.745 x SMA471(P).
Source: P. Swift, https://www.lookintobitcoin.com/charts/pi-cycle-bottom/
Implementation: x = log10(EMA150 / (0.745 x SMA471)); the published crossing is x <= 0. EMA weight 2/(150+1), started at the first
price (causal). Continuous ratio for the same reason as PI_CYCLE.
Rule (PROTOCOL § 5 B-signal, in common.b_signal): forecast = shipped_t + b (x_t - mean x), b = OLS slope of the shipped model's past
h-day errors on x over u + h <= t (>= 365 pairs), x clamped to its past 1st-99th percentile; h <= 365 only.
This file defines only the signal x (daily, data usable by each day). Batch 2."""
import math
import numpy as np
import common as C

META = dict(id="PI_CYCLE_BOTTOM", name="Pi Cycle Bottom ratio (log)", author="P. Swift",
            source="https://www.lookintobitcoin.com/charts/pi-cycle-bottom/", family="B", rule="B-signal", kin="MA_CROSS", ours=[], published="2026-12-21", needs=["PriceUSD"], pool_grid="daily",
            status="implemented", check=None, check_none_reason="family B: rule ours, shown only", source_verified=False)


def ema(x, n):
    a = 2.0 / (n + 1.0); out = np.empty(len(x)); e = float(x[0])
    for i, v in enumerate(x):
        e = e + a * (float(v) - e) if i else e; out[i] = e
    return out


def signal(D):
    e = ema(D.P, 150); out = np.log10(e / (0.745 * C.sma(D.P, 471)))
    out[:149] = np.nan                                     # EMA not yet warmed up
    return out
