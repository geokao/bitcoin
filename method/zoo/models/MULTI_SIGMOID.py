"""MULTI_SIGMOID — multi-sigmoid stack, K = 3 (10 parameters).
Formula: 10-parameter sigmoid sum; form not in the abstract. The paper's table gives K = 1 -> 4 parameters and
K = 3 -> 10 parameters, i.e. log10 P = b + sum_{k=1..3} L_k/(1 + exp(-s_k (t - c_k))) (1 + 3K parameters); this file implements
that sum and the check (in-sample R2 0.9742 at 2026-03-25) tests whether the reading reproduces the paper. t = days since genesis.
Source: Baquero & Menezes arXiv 2605.21316 https://arxiv.org/pdf/2605.21316
Implementation: least squares on data <= origin (variable projection, deterministic multi-start search; see fit_sig)."""
import math
import itertools
import numpy as np
import common as C
import core

META = dict(id="MULTI_SIGMOID", name="Multi-sigmoid stack (K = 3, 10 parameters)", author="Baquero & Menezes",
            source="https://arxiv.org/pdf/2605.21316", family="A", rule="A-wf", kin="SIGMOID", ours=[], published="2026-12-21",
            needs=["PriceUSD"], pool_grid="weekly", status="implemented",
            check=dict(fit_end="2026-03-25", value=0.9742, tolerance=0.004, quantity="in-sample R2 of the K = 3 multi-sigmoid on log10 price",
                       source="https://arxiv.org/pdf/2605.21316", span="Model params R2 \u03c3 log-lik AIC BIC \u2206AIC Multi-sigmoid (K=3) 10 0.9742 0.241"))
K_SIG = 3
FRACS = (0.0, 0.15, 0.3, 0.45, 0.6, 0.75, 0.9, 1.05)
RATES = (0.001, 0.004, 0.016)


def _design(d, th, K):
    """Columns [1, sigmoid_1, ..., sigmoid_K]; rate s_k = exp(th) with th clamped to [-30, 5] (s <= 148 per day: a step)."""
    cols = [np.ones_like(d)]
    with np.errstate(over="ignore", invalid="ignore"):
        for k in range(K):
            s = math.exp(min(5.0, max(-30.0, th[2 * k]))); c = th[2 * k + 1]
            cols.append(1.0 / (1.0 + np.exp(-np.clip(s * (d - c), -60, 60))))
    return np.column_stack(cols)


def _resid(th, d, y, K):
    X = _design(d, th, K); beta = np.linalg.lstsq(X, y, rcond=None)[0]
    return X @ beta - y


def fit_sig(d, y, K):
    """Least squares in log10 price; the linear parameters (b, L_k) are profiled out (variable projection). Search: every
    combination of K centres from FRACS of the data span x 3 starting rates, 40 evaluations each on the weekly subsample
    (every 7th day back from the last), then the best 4 refined on all days (400 evaluations); the lowest SSE is kept.
    Deterministic, a pure function of the data. (At 2026-03-25 this reaches the same optimum as 168 full-data starts.)"""
    t = len(y) - 1; idx = np.arange(t, -1, -7)[::-1]; dw, yw = d[idx], y[idx]
    d0, span = float(d[0]), float(d[-1] - d[0]); st = []
    for f in itertools.combinations(FRACS, K):
        for s in RATES:
            th = []
            for k in range(K): th += [math.log(s), d0 + f[k] * span]
            try:
                r = C.least_squares(_resid, np.array(th, float), args=(dw, yw, K), method="trf", x_scale="jac", max_nfev=40)
            except Exception:  # noqa: BLE001
                continue
            st.append((float(r.fun @ r.fun), [float(v) for v in r.x]))
    st.sort(key=lambda v: v[0]); best = None
    for _, th0 in st[:4]:
        try:
            r = C.least_squares(_resid, np.array(th0, float), args=(d, y, K), method="trf", x_scale="jac", max_nfev=400)
        except Exception:  # noqa: BLE001
            continue
        sse = float(r.fun @ r.fun)
        if best is None or sse < best[0]: best = (sse, [float(v) for v in r.x])
    th = best[1]; X = _design(d, th, K); beta = np.linalg.lstsq(X, y, rcond=None)[0]
    sst = float(((y - y.mean()) ** 2).sum())
    return dict(th=th, beta=[float(v) for v in beta], sse=best[0], r2=1.0 - best[0] / sst, n=len(y))


def _fitted(D, t):
    return C.memo("sigmoid-v2-K%d" % K_SIG, lambda d, y: fit_sig(d, y, K_SIG), (D.dsg[:t + 1], D.y[:t + 1]))


def fn(D, t, h):
    p = _fitted(D, t)
    X = _design(np.array([D.dsg[t] + h], float), p["th"], K_SIG)
    return float((X @ np.array(p["beta"]))[0])


def check_value(D, t): return _fitted(D, t)["r2"]
