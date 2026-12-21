"""BAQUERO_ORIGIN_SHIFT — power law with a shifted time origin.
Formula: P ~ (t - t0)^beta; the exponent varies ~3x with the origin. The source's worked case: log10 P =
alpha*log10(t + s) + c with s = 240 days ("a value motivated in Baquero and Tinoco"), t = days since 2009-01-03.
Source: Baquero & Menezes arXiv 2605.21316 https://arxiv.org/abs/2605.21316
Implementation: s fixed at 240 days; alpha, c refit by OLS on data <= origin; line at days_t + h."""
import math
import numpy as np
import common as C
import core

META = dict(id="BAQUERO_ORIGIN_SHIFT", name="Power law with time-origin shift s = 240 d", author="Baquero & Menezes",
            source="https://arxiv.org/abs/2605.21316", family="A", rule="A-wf", kin="PL_SHIFT", ours=[], published="2026-12-21",
            needs=["PriceUSD"], pool_grid="daily", status="implemented",
            check=dict(fit_end="2026-03-25", value=6.28, tolerance=0.08, quantity="OLS exponent alpha of log10 P on log10(days + 240)",
                       source="https://arxiv.org/pdf/2605.21316", span="but using a non-zero shift of, e.g., s = 240 days \u2014 a value motivated in Baquero and Tinoco"))
S = 240.0


def _fit(D, t):
    def f():
        if "xs" not in D.cache: D.cache["xs"] = np.log10(D.dsg + S)
        return C.ols(D.cache["xs"][:t + 1], D.y[:t + 1])
    return C.per_origin(D, "BAQ", t, f)


def fn(D, t, h):
    a, b = _fit(D, t)
    return a + b * math.log10(D.dsg[t] + h + S)


def check_value(D, t): return _fit(D, t)[1]
