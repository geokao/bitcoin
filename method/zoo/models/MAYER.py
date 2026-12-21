"""MAYER — Mayer Multiple anchor (200-day MA), under the generic B-anchor rule.
Formula: price / 200-day moving average.
Source: https://www.investopedia.com/mayer-multiple-definition-5221395
Rule (PROTOCOL § 5 B-anchor, in common.b_anchor): forecast = log10 A_t + g_t h + rho_h (r_t - m_t), r = log10(P/A), h <= 365 only.
This file defines only the anchor A (USD, daily, data <= each day)."""
import math
import numpy as np
import common as C

META = dict(id="MAYER", name="Mayer Multiple anchor (200-day MA)", author="T. Mayer", source="https://www.investopedia.com/mayer-multiple-definition-5221395", family="B", rule="B-anchor", kin="MA_SHORT", ours=[],
            published="2026-12-21", needs=["PriceUSD", "CapMVRVCur", "SplyCur", "IssTotNtv", "CapMrktCurUSD"], pool_grid="daily",
            status="implemented", check=None, check_none_reason="family B: rule ours, shown only")


def anchor(D):
    return C.sma(D.P, 200)
