"""GARCH_11_T — AR(1)-GARCH(1,1) with Student-t errors on daily log returns (kin GARCH; Amendment A3: it states its own range).
Formula (as the sources state it):
  r_t = c + phi r_(t-1) + u_t,   u_t = h_t z_t                     (Katsiampa 2017, section 2, one lag)
  h_t^2 = omega + alpha u_(t-1)^2 + beta h_(t-1)^2                  (Bollerslev 1986; Katsiampa 2017, Table A.1)
  z_t independent, Student-t with nu degrees of freedom, scaled to variance 1   (Bollerslev 1987)
Sources: Bollerslev, Journal of Econometrics 31 (1986) 307-327 and Review of Economics and Statistics 69 (1987) 542-547;
Katsiampa, Economics Letters 158 (2017) 3-6, accepted version https://shura.shu.ac.uk/16526/ (its own fits use normal errors).
Fit: maximum likelihood on every daily log return (in percent) from the first price to the origin, refit at each weekly origin;
365 returns or more. Bounds: omega > 0, alpha and beta > 0, alpha + beta <= 0.9999, |phi| < 0.99, nu from 2.05 to 200. The variance before
the first residual = the 0.94-weighted mean of the first 75 squared residuals of a least-squares AR(1). Three fixed starting
points; the highest likelihood among the three optimised points and the three starts is used, so every origin gets a fit.
Point (h = 1 to 3,652 days) = y_t + the sum of the h expected returns. The errors are symmetric, so this mean is also the median.
Range (h = 1 to 90) = point +- q, q = the 80th percentile of |sum of the h returns - its mean|: exact Student-t at 1 day; at 7, 30 and
90 days 20,000 simulated paths of the fitted model (one fixed seed for every origin). No other constant is chosen.
Check: the same code fitted to the dates of a published Student-t GARCH(1,1) fit on daily Bitcoin closes (Gyamerah 2019, Table 5,
1 January 2014 to 16 August 2019): beta 0.806773, standard error 0.023828; tolerance = two of its standard errors. That paper states
no AR term. The figure and the tolerance were written here before this file was first run.
Outcome (2026-12-23, before any score): the check FAILS, so this entry is shown and never counted. Ours is 0.864743, a gap of 0.057970.
The paper's Table 2 lists daily returns of +1.4744 and -0.8488 between those dates; the closes used here have +0.2241 and -0.2437, so its
price file holds values that ours doesn't. With two returns of that size put on random days of our series, beta lands inside the tolerance
in 45 of 60 tries (median 0.798), so the paper's data can explain the gap. The check was not replaced. The code was also compared with the
`arch` package 7.2.0 at eight dates from 2012 to 2026: the same likelihood at the same parameters, beta within 0.0001 and the half-width of
the range within 1.4%.
The fit sits on the bound alpha + beta = 0.9999 at all 69 dates looked at (every 8th week from 2016-07-10): shocks to the variance hardly fade."""
import math
import numpy as np
from scipy.optimize import minimize
from scipy.signal import lfilter
from scipy.special import digamma, expit, gammaln, stdtrit
import datetime as dt
import common as C

META = dict(id="GARCH_11_T", name="AR(1)-GARCH(1,1) with Student-t errors", author="T. Bollerslev; P. Katsiampa (on Bitcoin)",
            source="https://shura.shu.ac.uk/16526/", family="A", rule="A-wf", kin="GARCH", ours=[], published="2026-12-23",
            needs=["PriceUSD"], pool_grid="weekly", status="implemented",
            check=dict(fit_end="2019-08-16", value=0.806773, tolerance=0.047656, secondary=True,
                       quantity="beta of a GARCH(1,1) with Student-t errors, daily closes 2014-01-01 to 2019-08-16 (published standard error 0.023828)",
                       source="https://arxiv.org/pdf/1909.04903v1",
                       span="sGARCH(1,1)0.000036 0.192227 0.806773 3.200514"))
CHECK_START = dt.date(2014, 1, 1)
MIN_RET, H_MAX = 365, 3652
P_MAX, PHI_MAX, NU_MIN, NU_MAX = 0.9999, 0.99, 2.05, 200.0
PATHS, SEED, SIM_H = 20000, 20261220, (7, 30, 90)
STARTS = ((0.10, 0.85, 4.0), (0.20, 0.79, 3.0), (0.05, 0.93, 6.0))          # (alpha, beta, nu)
UNIT = 100.0 * math.log(10.0)                                                # log10 -> percent (natural log)


def _unpack(q):
    """free vector -> (c, phi, omega, alpha, beta, nu) inside the bounds"""
    p = P_MAX * expit(q[3]); a = p * expit(q[4])
    return q[0], PHI_MAX * math.tanh(q[1]), math.exp(q[2]), a, p - a, NU_MIN + (NU_MAX - NU_MIN) * expit(q[5])


def _pack(c, phi, om, al, be, nu):
    lg = lambda v: math.log(v / (1.0 - v))
    p = al + be
    return np.array([c, math.atanh(phi / PHI_MAX), math.log(om), lg(p / P_MAX), lg(al / p), lg((nu - NU_MIN) / (NU_MAX - NU_MIN))])


def _paths(par, r, bc):
    """residuals u_i and conditional variances s_i = h_i^2 of returns r[1:] (r[0] is the first lag)"""
    c, phi, om, al, be, _ = par
    u = r[1:] - c - phi * r[:-1]
    x = np.empty(len(u)); x[0] = om + (al + be) * bc; x[1:] = om + al * u[:-1] ** 2
    return u, lfilter([1.0], [1.0, -be], x)


def _nll(q, r, bc):
    """minus the mean log-likelihood and its gradient in the free vector (the variance recursion's gradient by one backward pass)"""
    par = _unpack(q); c, phi, om, al, be, nu = par; u, s = _paths(par, r, bc); n = len(u)
    k = u * u / (s * (nu - 2.0)); w = k / (1.0 + k); lk = np.log1p(k)
    ll = n * (gammaln((nu + 1) / 2) - gammaln(nu / 2) - 0.5 * math.log(math.pi * (nu - 2.0))) - 0.5 * np.log(s).sum() - 0.5 * (nu + 1) * lk.sum()
    if not np.isfinite(ll): return 1e10, np.zeros(6)
    gs = ((nu + 1.0) * w - 1.0) / (2.0 * s)                                  # d ll / d s_i
    gu = -(nu + 1.0) * u / (s * (nu - 2.0) * (1.0 + k))                      # d ll / d u_i, variance held
    lam = lfilter([1.0], [1.0, -be], gs[::-1])[::-1]                         # adjoint of the recursion
    gu[:-1] += 2.0 * al * u[:-1] * lam[1:]
    d_c, d_phi, d_om = -gu.sum(), -(gu * r[:-1]).sum(), lam.sum()
    d_al = lam[0] * bc + (lam[1:] * u[:-1] ** 2).sum(); d_be = lam[0] * bc + (lam[1:] * s[:-1]).sum()
    d_nu = n * (0.5 * digamma((nu + 1) / 2) - 0.5 * digamma(nu / 2) - 0.5 / (nu - 2.0)) - 0.5 * lk.sum() + 0.5 * (nu + 1) * w.sum() / (nu - 2.0)
    p = al + be; sp, sa, sn = expit(q[3]), al / p, expit(q[5]); dp = P_MAX * sp * (1.0 - sp)
    g = np.array([d_c, d_phi * PHI_MAX * (1.0 - math.tanh(q[1]) ** 2), d_om * om, dp * (sa * d_al + (1.0 - sa) * d_be),
                  p * sa * (1.0 - sa) * (d_al - d_be), d_nu * (NU_MAX - NU_MIN) * sn * (1.0 - sn)])
    return -ll / n, -g / n


def _estimate(r):
    """maximum-likelihood fit on percent returns r: (parameters, last residual, last variance, mean log-likelihood, starts that converged)"""
    X = np.column_stack([np.ones(len(r) - 1), r[:-1]]); b, *_ = np.linalg.lstsq(X, r[1:], rcond=None); u0 = r[1:] - X @ b
    w = 0.94 ** np.arange(min(75, len(u0))); bc = float((w / w.sum() * u0[:len(w)] ** 2).sum()); v = float(np.mean(u0 ** 2))
    best = None; good = 0
    for al, be, nu in STARTS:
        q0 = _pack(float(np.median(r)), 0.0, v * (1.0 - al - be), al, be, nu)
        try:
            o = minimize(_nll, q0, args=(r, bc), jac=True, method="BFGS", options=dict(gtol=1e-6, maxiter=500)); cand = [(float(o.fun), o.x), (_nll(q0, r, bc)[0], q0)]
            good += int(np.abs(o.jac).max() < 1e-4)
        except (FloatingPointError, OverflowError, ValueError):
            cand = [(_nll(q0, r, bc)[0], q0)]
        for f, q in cand:
            if np.isfinite(f) and (best is None or f < best[0]): best = (f, q)
    par = _unpack(best[1]); u, s = _paths(par, r, bc)
    return [float(x) for x in par], float(u[-1]), float(s[-1]), -best[0], good


def _halfwidths(par, u_t, s_t):
    """{h: 80th percentile of |sum of h returns - its mean|} in percent, from the fitted model at the origin"""
    c, phi, om, al, be, nu = par; unit = math.sqrt((nu - 2.0) / nu); s1 = om + al * u_t ** 2 + be * s_t
    out = {1: float(stdtrit(nu, 0.90)) * unit * math.sqrt(s1)}
    z = np.random.default_rng(SEED).standard_t(nu, size=(max(SIM_H), PATHS)) * unit
    s = np.full(PATHS, s1); dev = np.zeros(PATHS); tot = np.zeros(PATHS); j = int(0.8 * (PATHS - 1))
    for i in range(max(SIM_H)):
        u = np.sqrt(s) * z[i]; dev = phi * dev + u; tot += dev; s = om + al * u * u + be * s
        if i + 1 in SIM_H: out[i + 1] = float(np.partition(np.abs(tot), j)[j])
    return out


def _fit(y):
    """everything a forecast needs from the log10 closes y (data to the origin only), as a plain list"""
    r = np.diff(y) * UNIT; par, u_t, s_t, ll, good = _estimate(r); q = _halfwidths(par, u_t, s_t)
    return par + [u_t, s_t, float(r[-1]), ll, float(good)] + [q[h] for h in (1, 7, 30, 90)]


def forecast_from(y, h):
    """(low, high, point) in log10 from the closes y alone; low = high = None beyond 90 days; None under 365 returns"""
    if h > H_MAX or len(y) - 1 < MIN_RET: return None
    f = C.memo("garch11t", _fit, (y,)); c, phi, r_t = f[0], f[1], f[8]; m = c / (1.0 - phi)
    p = float(y[-1] + (h * m + phi * (1.0 - phi ** h) / (1.0 - phi) * (r_t - m)) / UNIT)
    if h not in C.NEAR: return None, None, p
    w = f[11 + C.NEAR.index(h)] / UNIT
    return p - w, p + w, p


def fn(D, t, h):
    f = forecast_from(D.y[:t + 1], h)
    return None if f is None else f[2]


def band(D, t, h, leak=False):
    """the model's own 80% range (Amendment A3); leak=True reads one day past the origin (the injected leak of the look-ahead control)"""
    return forecast_from(D.y[:t + 2] if leak else D.y[:t + 1], h) if h in C.NEAR else None


def check_value(D, t):
    return _estimate(np.diff(D.y[D.idx(CHECK_START):t + 1]) * UNIT)[0][4]
