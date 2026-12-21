"""M2 — US M2 6-month change, under the generic B-signal rule (a correction of the shipped model).
Formula (as the source states it): x = log10 change of FRED M2SL over the 6 months to the latest usable month (month m usable from the 1st of month m+2).
Source: https://www.lynalden.com/bitcoin-a-global-liquidity-barometer/
Rule (PROTOCOL § 5 B-signal, in common.b_signal): forecast = shipped_t + b (x_t - mean x), b = OLS slope of the shipped model's past
h-day errors on x over u + h <= t (>= 365 pairs), x clamped to its past 1st-99th percentile; h <= 365 only.
This file defines only the signal x (daily, data usable by each day)."""
import math
import numpy as np
import common as C

META = dict(id="M2", name="US M2 6-month change", author="L. Alden (global liquidity thesis)", source="https://www.lynalden.com/bitcoin-a-global-liquidity-barometer/", family="B", rule="B-signal", kin="LIQUIDITY", ours=[],
            published="2026-12-21", needs=["PriceUSD", "CapMVRVCur", "CapMrktCurUSD", "IssTotNtv", "HashRate", "FearGreed", "M2SL"],
            pool_grid="daily", status="implemented", check=None, check_none_reason="family B: rule ours, shown only")


def signal(D):
    rows = sorted(D.rows("M2SL"))                     # (obs month, value, usable date), only rows usable by the data end
    out = np.full(len(D.days), np.nan); j = -1
    for i, d in enumerate(D.days):
        while j + 1 < len(rows) and rows[j + 1][2] <= d: j += 1
        if j >= 6 and rows[j - 6][0] == C.add_months(rows[j][0], -6):
            out[i] = math.log10(rows[j][1]) - math.log10(rows[j - 6][1])
    return out
