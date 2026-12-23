"""TSMOM — time-series momentum: the volatility-scaled past 12-month return as the predictor of the next h days (kin MOMENTUM).
Formula (as the source states it, Moskowitz, Ooi & Pedersen 2012):
  regression (their eq. 2): r_t / s_(t-1) = a + b r_(t-h) / s_(t-h-1) + e, both returns scaled by their ex ante volatility;
  ex ante variance (their eq. 1, here per day): s_t^2 = sum over i >= 0 of (1 - d) d^i (r_(t-i) - rbar_t)^2, rbar_t the average return under
  the same weights, d chosen so that the weights' center of mass d / (1 - d) = 60 days;
  every return is divided by the volatility known before that return began; "TSMOM" is their 12-month look-back.
Sources: Journal of Financial Economics 104 (2012) 228-250, https://fairmodel.econ.yale.edu/ec439/jpde.pdf (futures, not Bitcoin).
Bitcoin: Liu & Tsyvinski, Review of Financial Studies 34 (2021) 2689-2727 (NBER working paper 24877, 2018) report momentum at one to four
weeks, not at 12 months; a 7-day look-back is a sensitivity run (PREREG-2026-12-23-PASS3.md, section 4).
Implementation (choices the sources leave open, fixed before any score):
  - y = log10 close; x_t = (y_t - y_(t-365)) / (s_(t-365) sqrt 365): the size of the past 12-month return, not only its sign (their Panel A),
    over the volatility known when it began, as in eq. 2;
  - target w = (y_(u+h) - y_u) / (s_u sqrt h) on every past day u with u + h <= t, least squares w = a_h + b_h x, 365 pairs or more;
  - forecast = y_t + s_t sqrt h (a_h + b_h x_t), for h up to 3,652 days;
  - the weights are normalised to sum to one over the returns available; s_t is used from the 60th return on (the weights' center of mass),
    because the first few returns give a volatility near zero;
  - range at 1-90 days: the generic rule of PROTOCOL section 5.
No published figure for this form on Bitcoin was found, so there is no check."""
import math
import numpy as np
from scipy.signal import lfilter
import common as C

META = dict(id="TSMOM", name="Time-series momentum (12-month return, volatility-scaled)", author="T. Moskowitz, Y. H. Ooi & L. H. Pedersen",
            source="https://fairmodel.econ.yale.edu/ec439/jpde.pdf", family="A", rule="A-wf", kin="MOMENTUM", ours=[], published="2026-12-23",
            needs=["PriceUSD"], pool_grid="daily", status="implemented", check=None,
            check_none_reason="the source's regressions are on futures; no published figure for this form on Bitcoin was found")
COM, LOOK, MIN_PAIRS, H_MAX = 60.0, 365, 365, 3652
MIN_VOL = 60                                                 # returns needed before s_t is used
DEC = COM / (1.0 + COM)


def ex_ante_vol(y):
    """s_t for every day (nan before the 60th return); y = log10 closes; causal, so a shared prefix gives identical values"""
    r = np.diff(y); w = 1.0 - DEC ** np.arange(1, len(r) + 1); f = lambda v: lfilter([1.0 - DEC], [1.0, -DEC], v) / w
    m = f(r); s = np.sqrt(np.maximum(f(r * r) - m * m, 0.0)); s[s <= 0] = np.nan; s[:MIN_VOL - 1] = np.nan
    return np.r_[np.nan, s]


def _prep(D, h, look=LOOK):
    k = ("TSMOM", look, h)
    if k in D.cache: return D.cache[k]
    if ("TSMOM", look) not in D.cache:
        s = ex_ante_vol(D.y); x = np.full(len(D.y), np.nan); x[look:] = (D.y[look:] - D.y[:-look]) / (s[:-look] * math.sqrt(look))
        D.cache[("TSMOM", look)] = (s, x)
    s, x = D.cache[("TSMOM", look)]; m = D.last + 1 - h
    w = (D.y[h:] - D.y[:m]) / (s[:m] * math.sqrt(h)); ok = np.isfinite(w) & np.isfinite(x[:m]); a = np.where(ok, x[:m], 0.0); b = np.where(ok, w, 0.0)
    D.cache[k] = (s, x, [np.cumsum(v) for v in (ok.astype(float), a, b, a * a, a * b)])
    return D.cache[k]


def fn(D, t, h, look=LOOK):
    if h > H_MAX or t - h < 0: return None
    s, x, S = _prep(D, h, look); n, sx, sw, sxx, sxw = (v[t - h] for v in S)
    if n < MIN_PAIRS or not (np.isfinite(x[t]) and np.isfinite(s[t])): return None
    den = n * sxx - sx * sx
    if den <= 0: return None
    b = (n * sxw - sx * sw) / den; a = (sw - b * sx) / n
    return float(D.y[t] + s[t] * math.sqrt(h) * (a + b * x[t]))
