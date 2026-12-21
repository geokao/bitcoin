"""PLANC_T1 — calendar median quantile regression (PlanC trend test T1).
Formula: same regressors as C_LINE (log10 P on log10 days since genesis), tau = 0.5 quantile regression.
Source: PlanC quantile power-law family, https://x.com/TheRealPlanC (test T1 in method/test_planc_trend.py).
Implementation: common.qr (HiGHS LP, copied from test_planc_trend) on data <= origin; line at days_t + h."""
import math
import numpy as np
import common as C
import core

META = dict(id="PLANC_T1", name="Calendar median quantile power law", author="PlanC", source="https://x.com/TheRealPlanC",
            family="A", rule="A-wf", kin="PL_QUANT", ours=[], published="2026-12-21", needs=["PriceUSD"], pool_grid="weekly",
            status="implemented", check=None, check_none_reason="no published median-QR calendar coefficients or values found")


def fn(D, t, h):
    a, b = C.qr_fit(D.X[:t + 1], D.y[:t + 1], 0.5)
    return a + b * math.log10(D.dsg[t] + h)
