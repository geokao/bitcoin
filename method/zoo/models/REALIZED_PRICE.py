"""REALIZED_PRICE — Realized price (P / MVRV), under the generic B-anchor rule.
Formula: RP = PriceUSD / CapMVRVCur (realized cap / supply).
Source: https://charts.bitbo.io/realized-price/
Rule (PROTOCOL § 5 B-anchor, in common.b_anchor): forecast = log10 A_t + g_t h + rho_h (r_t - m_t), r = log10(P/A), h <= 365 only.
This file defines only the anchor A (USD, daily, data <= each day)."""
import math
import numpy as np
import common as C

META = dict(id="REALIZED_PRICE", name="Realized price (P / MVRV)", author="Coin Metrics; Bitbo", source="https://charts.bitbo.io/realized-price/", family="B", rule="B-anchor", kin="REALIZED", ours=[],
            published="2026-12-21", needs=["PriceUSD", "CapMVRVCur", "SplyCur", "IssTotNtv", "CapMrktCurUSD"], pool_grid="daily",
            status="implemented", check=None, check_none_reason="family B: rule ours, shown only")


def anchor(D):
    return D.P / D.mvrv
