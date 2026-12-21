"""MA200W — 200-week moving average, under the generic B-anchor rule.
Formula: 200-week (1,400-day) simple moving average of price.
Source: https://charts.bitbo.io/ma-200w/
Rule (PROTOCOL § 5 B-anchor, in common.b_anchor): forecast = log10 A_t + g_t h + rho_h (r_t - m_t), r = log10(P/A), h <= 365 only.
This file defines only the anchor A (USD, daily, data <= each day)."""
import math
import numpy as np
import common as C

META = dict(id="MA200W", name="200-week moving average", author="Bitbo", source="https://charts.bitbo.io/ma-200w/", family="B", rule="B-anchor", kin="MA_LONG", ours=[],
            published="2026-12-21", needs=["PriceUSD", "CapMVRVCur", "SplyCur", "IssTotNtv", "CapMrktCurUSD"], pool_grid="daily",
            status="implemented", check=None, check_none_reason="family B: rule ours, shown only")


def anchor(D):
    return C.sma(D.P, 1400)
