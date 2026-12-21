"""C_LINE — calendar power law (OLS log10 price on log10 days since 2009-01-03).
Formula: log10 P = a + n*log10(days since genesis); coefficients refit by OLS on all data <= origin.
Source: Santostasi family; Baquero & Menezes arXiv 2605.21316 https://arxiv.org/abs/2605.21316 (P ~ t^beta, beta ~ 5.7).
Implementation: core.Data.fit (prefix-sum OLS on indices 0..t) and core.trend_at(t + h)."""
import math
import numpy as np
import common as C
import core

META = dict(id="C_LINE", name="Calendar power law (OLS)", author="Santostasi family; Baquero & Menezes",
            source="https://arxiv.org/abs/2605.21316", family="A", rule="A-wf", kin="PL_CAL", ours=[7], published="2026-12-21",
            needs=["PriceUSD"], pool_grid="daily", status="implemented",
            check=dict(fit_end="2026-03-25", value=5.644, tolerance=0.05, quantity="OLS exponent of log10 P on log10(days since 2009-01-03)",
                       source="https://arxiv.org/pdf/2605.21316",
                       span="The slight difference at each endpoint accounts for the \u223c0.8% gap between our fitted exponent (\u02c6\u03b1 = 5.644) and theirs"))


def fn(D, t, h):
    a, n = C.per_origin(D, "T0", t, lambda: D.D.fit(t))
    return core.trend_at(D.D, a, n, t, h)


def check_value(D, t): return D.D.fit(t)[1]
