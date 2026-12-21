"""PLANC_T3 — block-height median quantile regression (PlanC trend test T3).
Formula: log10 P on log10 height, tau = 0.5; future height = h0 + 144*d.
Source: PlanC, https://x.com/TheRealPlanC (test T3 in method/test_planc_trend.py).
Implementation: common.qr on (log10 height, log10 P) for data <= origin; common.fut_height rule "144"."""
import math
import numpy as np
import common as C
import core

META = dict(id="PLANC_T3", name="Block-height median quantile power law", author="PlanC", source="https://x.com/TheRealPlanC",
            family="A", rule="A-wf", kin="PL_QUANT", ours=[], published="2026-12-21", needs=["PriceUSD", "BlkCnt"], pool_grid="weekly",
            status="implemented", check=None, check_none_reason="no published block-height median-QR coefficients found")


def fn(D, t, h):
    a, b = C.qr_fit(D.H[:t + 1], D.y[:t + 1], 0.5)
    return a + b * math.log10(C.fut_height(D, t, h, "144"))
