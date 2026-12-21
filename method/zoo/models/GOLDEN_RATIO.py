"""GOLDEN_RATIO — Golden Ratio Multiplier anchor (350-day MA), under the generic B-anchor rule.
Formula: 350-DMA x {1.6, 2, 3, 5, 8, 13, 21} (unconfirmed multipliers); the anchor here is the 350-day MA itself.
Source: https://charts.bitbo.io/golden-ratio/
Rule (PROTOCOL § 5 B-anchor, in common.b_anchor): forecast = log10 A_t + g_t h + rho_h (r_t - m_t), r = log10(P/A), h <= 365 only.
This file defines only the anchor A (USD, daily, data <= each day)."""
import math
import numpy as np
import common as C

META = dict(id="GOLDEN_RATIO", name="Golden Ratio Multiplier anchor (350-day MA)", author="P. Swift", source="https://charts.bitbo.io/golden-ratio/", family="B", rule="B-anchor", kin="MA_SHORT", ours=[],
            published="2026-12-21", needs=["PriceUSD", "CapMVRVCur", "SplyCur", "IssTotNtv", "CapMrktCurUSD"], pool_grid="daily",
            status="implemented", check=None, check_none_reason="family B: rule ours, shown only")


def anchor(D):
    return C.sma(D.P, 350)
