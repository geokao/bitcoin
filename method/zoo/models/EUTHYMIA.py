"""EUTHYMIA — "My BTC Cycle Model": a daily-refit power-law trend plus a fan built from that trend's own past errors (median = point).
Formula (as the source states it, docs/ROBUSTNESS.md § 1-2, read 2026-12-21):
  trend: log10(price) = a + b * log10(days since 3 Jan 2009), least squares on every daily close, refit every day on data up to that day.
  fan: for every past day u since 2012, the error at horizon h = actual log price at u + h minus the trend fitted at u; the error is
  regressed on r0 (how far price was from trend at u); the leftover errors give the 5/25/50/75/95% bands; recent cycles count more
  (half-life 4 years); weighted least squares + weighted empirical quantiles; horizons up to 1,600 days.
Source: https://github.com/Euthymia686/my-btc-cycle-model/blob/main/docs/ROBUSTNESS.md (rules frozen 2026-10-25 as its v2).
Point used here: the fan's median = trend_t(t + h) + c0 + c1 * r0_t + weighted median of the leftover errors.
Implementation (choices the source leaves open, fixed before the check was computed):
  - origins u run daily from 2012-01-01 with u + h <= t (no hindsight); r0_u = log10 P_u - trend_u(u);
  - weight w_u = 0.5 ** ((t - u) / 1461), age counted from the forecast origin t;
  - weighted median = the smallest leftover error whose cumulative weight reaches half the total;
  - fewer than 365 error pairs -> None; h > 1600 -> None (the source's horizon limit).
The model's own fan quantiles are not used: PROTOCOL § 5 gives every point model one band rule.
Check: the source's own fan median for Dec 15 2028 from the 2026-10-24 close ($226,237)."""
import datetime as dt
import math
import numpy as np
import common as C

META = dict(id="EUTHYMIA", name="My BTC Cycle Model (trend + error-regression fan, median)", author="Euthymia686",
            source="https://github.com/Euthymia686/my-btc-cycle-model/blob/main/docs/ROBUSTNESS.md", family="A", rule="A-wf",
            kin="PL_CAL", ours=[], published="2026-10-25", needs=["PriceUSD"], pool_grid="daily", status="implemented",
            check=dict(fit_end="2026-10-24", value=226237.0, tolerance=0.05, compare="log10",
                       quantity="fan median (USD) for 2028-12-15 from the 2026-10-24 close",
                       source="https://github.com/Euthymia686/my-btc-cycle-model/blob/main/docs/ROBUSTNESS.md",
                       span="Today's fan for Dec 15 2028 (from the 2026-10-24 close): 5%: $77,305 · 25%: $150,038 · median: $226,237"))

U0 = dt.date(2012, 1, 1)
HALF_LIFE = 1461.0
H_MAX = 1600
MIN_PAIRS = 365
CHECK_TARGET = dt.date(2028, 12, 15)


def _trend(D):
    """a_u, n_u: the OLS power law fitted on indices 0..u, for every u (prefix sums, as core.Data.fit)."""
    k = ("EUTHYMIA", "trend")
    if k not in D.cache:
        x = np.asarray(D.X, float); y = np.asarray(D.y, float); m = np.arange(1, len(x) + 1, dtype=float)
        sx, sy, sxx, sxy = np.cumsum(x), np.cumsum(y), np.cumsum(x * x), np.cumsum(x * y)
        with np.errstate(divide="ignore", invalid="ignore"):
            n = (m * sxy - sx * sy) / (m * sxx - sx * sx)
        a = (sy - n * sx) / m
        D.cache[k] = (a, n)
    return D.cache[k]


def fn(D, t, h):
    if h > H_MAX: return None
    u0 = D.idx(U0); u1 = t - h
    if u1 - u0 + 1 < MIN_PAIRS: return None
    a, n = _trend(D)
    u = np.arange(u0, u1 + 1)
    e = D.y[u + h] - (a[u] + n[u] * np.log10(D.dsg[u] + h))
    r0 = D.y[u] - (a[u] + n[u] * D.X[u])
    w = 0.5 ** ((t - u) / HALF_LIFE)
    A = np.column_stack([np.ones(len(u)), r0]) * np.sqrt(w)[:, None]
    c, *_ = np.linalg.lstsq(A, e * np.sqrt(w), rcond=None)
    res = e - (c[0] + c[1] * r0)
    o = np.argsort(res, kind="mergesort"); cw = np.cumsum(w[o])
    med = float(res[o][np.searchsorted(cw, 0.5 * cw[-1])])
    r0_t = D.y[t] - (a[t] + n[t] * D.X[t])
    return float(a[t] + n[t] * math.log10(D.dsg[t] + h) + c[0] + c[1] * r0_t + med)


def check_value(D, t):
    h = (CHECK_TARGET - D.days[t]).days
    v = fn(D, t, h)
    return None if v is None else 10 ** v
