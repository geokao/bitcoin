"""PLANC_T4 — PlanC quantile / refraction model with tanh decay (T4 form, refit walk-forward).
Formula: anchor A = 5% quantile regression log10 A = b0 + b1 log10 h; line = log10 A + z*(1 - tanh(c*h/2e5)^(5/4));
site coefficients -29.445 + 5.722 log10 h, c .1968, z(median) .5301 (those fixed constants are PLANC_PERCENTILE).
Source: PlanC https://jowat14.substack.com/p/modellin-predictin-and-pricin
Implementation: common.fit_t4 (copied from test_planc_trend: c on a 0.005 grid, z = median of x / S) on data <= origin."""
import math
import numpy as np
import common as C
import core

META = dict(id="PLANC_T4", name="PlanC refraction (5% anchor + tanh decay), walk-forward", author="PlanC",
            source="https://jowat14.substack.com/p/modellin-predictin-and-pricin", family="A", rule="A-wf", kin="PL_DECAY", ours=[],
            published="2026-12-21", needs=["PriceUSD", "BlkCnt"], pool_grid="weekly", status="implemented", check=None,
            check_none_reason="coefficients exist only in a third-party page's code, with no PlanC fit date")


def fn(D, t, h):
    p = C.t4_fit(D, t)
    return C.g_fut(D, "T4", p, t, h, "144")
