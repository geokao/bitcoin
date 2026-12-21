"""AHR999 — the ahr999 index, under the generic B-signal rule.
Formula (rebuilt from a secondary description, 2026-12-21; the source page was not opened, so the URL and wording are unverified: source_verified=False): Valuation_d = 10^(5.84 log10(d) - 17.01), d = days since 2009-01-03; ahr999 = (P / 200-day geometric-mean
cost) x (P / Valuation_d); zones < 0.45 buy, 0.45-1.2 accumulate, > 1.2 wait.
Source: ahr999, https://ahr999.com/
Implementation: x = log10(ahr999); 200-day geometric mean = 10^(200-day SMA of log10 P). The valuation line alone (fixed
coefficients, publication date not stated) is a near-copy of BURGER_CORRIDOR and is not registered separately.
Rule (PROTOCOL § 5 B-signal, in common.b_signal): forecast = shipped_t + b (x_t - mean x), b = OLS slope of the shipped model's past
h-day errors on x over u + h <= t (>= 365 pairs), x clamped to its past 1st-99th percentile; h <= 365 only.
This file defines only the signal x (daily, data usable by each day). Batch 2."""
import math
import numpy as np
import common as C

META = dict(id="AHR999", name="ahr999 index (log)", author="ahr999",
            source="https://ahr999.com/", family="B", rule="B-signal", kin="AHR999", ours=[], published="2026-12-21", needs=["PriceUSD"], pool_grid="daily",
            status="implemented", check=None, check_none_reason="family B: rule ours, shown only", source_verified=False)


def signal(D):
    gm = C.sma(D.y, 200)                                   # log10 of the 200-day geometric mean
    val = 5.84 * np.log10(D.dsg) - 17.01
    return (D.y - gm) + (D.y - val)
