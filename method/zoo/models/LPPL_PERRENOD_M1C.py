"""LPPL_PERRENOD_M1C — Perrenod log-periodic power law, variant M1c (two free modes, the site 8-parameter form).
Formula: site 8p form: log10 P = -1.9112 + 5.6772 log10 T + 0.146518 cos(9.0111 ln T - 1.99509)
+ 0.12504 cos(31.618 ln T + 0.7552), T = days/365.2422; walk-forward variants M1a (one mode) / M1c (two free modes).
Source: S. Perrenod https://stephenperrenod.substack.com/p/bitcoins-not-so-hidden-structure
Implementation: common.fit_cand (omega grid by exact OLS, then bounded least squares), refit on
data <= origin; forecast = the fitted curve at days_t + h. Check: log-periodic spacing lambda = exp(2 pi / omega) of the
fundamental (lowest-omega) mode, fit to the article date."""
import math
import numpy as np
import common as C
import core

META = dict(id="LPPL_PERRENOD_M1C", name="Perrenod log-periodic power law (M1c)", author="S. Perrenod",
            source="https://stephenperrenod.substack.com/p/bitcoins-not-so-hidden-structure", family="A", rule="A-wf", kin="LPPL", ours=[],
            published="2026-12-21", needs=["PriceUSD"], pool_grid="weekly", status="implemented",
            check=dict(fit_end="2026-06-01", value=2.045, tolerance=0.035, quantity="log-periodic spacing lambda of the fundamental mode",
                       source="https://stephenperrenod.substack.com/p/bitcoins-not-so-hidden-structure",
                       span="The fundamental log-periodicity parameter has been repeatedly found to be in the range \u03bb = 2.01 to 2.08 throughout these various tests."))
CAND = "M1c"


def fn(D, t, h):
    r = C.lppl_fit(D, CAND, t)
    return C.m_line(CAND, r["p"], D.dsg[t], h)


def check_value(D, t):
    r = C.lppl_fit(D, CAND, t)
    return math.exp(2 * math.pi / min(r["w"]))
