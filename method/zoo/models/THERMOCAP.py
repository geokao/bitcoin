"""THERMOCAP — Thermocap price, under the generic B-anchor rule.
Formula: thermocap = cumulative sum of (daily subsidy x price); multiple = market cap / thermocap. Anchor price = thermocap / supply
(cumulated from the first priced day, 2010-07-18; issuance before that was valued at about zero).
Source: https://charts.bitbo.io/thermocap-multiple/
Rule (PROTOCOL § 5 B-anchor, in common.b_anchor): forecast = log10 A_t + g_t h + rho_h (r_t - m_t), r = log10(P/A), h <= 365 only.
This file defines only the anchor A (USD, daily, data <= each day)."""
import math
import numpy as np
import common as C

META = dict(id="THERMOCAP", name="Thermocap price", author="C. Oliveira (Glassnode)", source="https://charts.bitbo.io/thermocap-multiple/", family="B", rule="B-anchor", kin="MINER_COST", ours=[],
            published="2026-12-21", needs=["PriceUSD", "CapMVRVCur", "SplyCur", "IssTotNtv", "CapMrktCurUSD"], pool_grid="daily",
            status="implemented", check=None, check_none_reason="family B: rule ours, shown only")


def anchor(D):
    sub = D.series("IssTotNtv"); sp = D.series("SplyCur")
    return np.cumsum(np.nan_to_num(sub) * D.P) / sp
