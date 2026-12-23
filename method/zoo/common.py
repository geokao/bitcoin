"""zoo/common.py — every shared helper of the standing rival-model test (PROTOCOL.md v1.0, frozen 2026-12-21; Amendments A1-A3).

Data loading (avail lags applied), origins and windows, EWMA sigma, the one band rule, Winkler, median miss, the moving-block
bootstrap with ONE draw set per (window, length), the max-statistic reality check, the three bins, kin counts, and the generic
A-wf / A-fixed / B-anchor / B-signal / C / R rules. No model writes its own version of any of these.
Functions marked `# from <file>` are copied verbatim from the project's frozen test scripts (so the harness sha covers them);
the only import from outside zoo/ is ../core.py. Every path is resolved relative to this file; a working copy whose layout
differs from the public repository names its own paths in zoo/paths.local.json (untracked; keys main_data, params).
Errors are log10, forecast - actual, unless a function says otherwise."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")          # bitwise-repeatable BLAS (look-ahead equality is tested at max diff 0)
import sys, json, math, hashlib, tempfile, bisect, importlib.util, datetime as dt
import numpy as np
from scipy.optimize import linprog, least_squares
from scipy import sparse

ZOO = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(ZOO)
sys.path.insert(0, ROOT)
import core   # noqa: E402

_LOCAL = os.path.join(ZOO, "paths.local.json")
_LP = json.load(open(_LOCAL)) if os.path.exists(_LOCAL) else {}


def _path(key, default): return os.path.normpath(os.path.join(ZOO, _LP[key])) if key in _LP else default


# repository layout: method/data/ (get_data.py output, test_nearterm.py + test_horizons.py results), docs/params.json
CM_FILE = _path("main_data", os.path.join(ROOT, "data", "coinmetrics-btc-2026-12-19.json"))
EXTRA_FILE = os.path.join(ZOO, "data", "extra-2026-12-23.json")          # A3 (c): the 2026-12-21 file's nine series + TxVolUSD
NEAR_STORED = os.path.join(ROOT, "data", "nearterm", "results.json")
HOR_STORED = os.path.join(ROOT, "data", "horizons", "results.json")
PARAMS_FILE = _path("params", os.path.join(os.path.dirname(ROOT), "docs", "params.json"))
MODELS_DIR = os.path.join(ZOO, "models")
DATA_END = "2026-12-19"
DATA_SHA_PROTOCOL = "56c4341b3c6adbd82cc6f512fa24ef920a81fb7a84961dce24e99c1d2d3ff609"   # PROTOCOL § 2 + A1 (b): run.py aborts otherwise

HZ = [1, 7, 30, 90, 180, 365, 1826, 3652]
NEAR = [1, 7, 30, 90]
LONG = [180, 365, 1826, 3652]
DECIDABLE_MAX = 365
LAM = 0.94
POOL0 = dt.date(2011, 1, 1)
WEEK0 = dt.date(2011, 1, 2)                 # first Sunday on/after POOL0; the G13/G16 grids sit on this weekly grid
WSTART = {"W13": dt.date(2013, 1, 6), "W16": dt.date(2016, 7, 10), "W19": dt.date(2019, 1, 6), "W22": dt.date(2022, 1, 2)}
LA_DATES = ["2013-06-30", "2016-07-10", "2018-12-16", "2020-05-10", "2022-06-19", "2024-09-29"]
DRAWS, SEED = 2000, 20261220
WALPHA = 0.2                                # 80% interval -> Winkler penalty 2/alpha = 10
MIN_PAIRS = 365
MIN_Z = 200
MIN_N, MIN_EB = 52, 8
SHIPPED = {1: "RW_VOL", 7: "PULL_VOL", 30: "RW_VOL", 90: "RW_VOL", 180: "B_ENS", 365: "B_ENS", 1826: "B_LINE", 3652: "B_LINE"}
ZLN10 = 1.0 / math.log(10.0)


def primary(h): return "W13" if h == 3652 else "W16"


def block(h):
    """PROTOCOL § 3: block = ceil(h/7) weeks, with the stated values 13 weeks for h <= 30 and 26 for 90 (as test_nearterm)."""
    if h <= 30: return 13
    if h == 90: return 26
    return math.ceil(h / 7)


def sha_file(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()


def code_text(path):
    """A module's source with every docstring's lines removed (module, class and function docstrings, found with ast).
    PROTOCOL A1: core.py enters the harness sha this way, because the public copy differs from the working copy only in a
    scrubbed docstring; behaviour is unchanged by docstrings."""
    import ast
    src = open(path, encoding="utf-8").read(); drop = set()
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and node.body:
            s0 = node.body[0]
            if isinstance(s0, ast.Expr) and isinstance(s0.value, ast.Constant) and isinstance(s0.value.value, str):
                drop.update(range(s0.lineno, s0.end_lineno + 1))
    return "".join(l for i, l in enumerate(src.splitlines(True), 1) if i not in drop)


def harness_sha():
    """sha256(run.py + common.py + core.py + PROTOCOL.md), PROTOCOL § 8; core.py as code_text (A1)."""
    h = hashlib.sha256()
    h.update(open(os.path.join(ZOO, "run.py"), "rb").read()); h.update(open(os.path.join(ZOO, "common.py"), "rb").read())
    h.update(code_text(os.path.join(ROOT, "core.py")).encode("utf-8")); h.update(open(os.path.join(ZOO, "PROTOCOL.md"), "rb").read())
    return h.hexdigest()


def data_sha():
    h = hashlib.sha256(); h.update(open(CM_FILE, "rb").read()); h.update(open(EXTRA_FILE, "rb").read()); return h.hexdigest()


# ================================================================ data
def add_months(d, k):   # first day of the month k months after d's month
    m = d.year * 12 + d.month - 1 + k
    return dt.date(m // 12, m % 12 + 1, 1)


def avail_date(obs, lag):
    """Date from which an observation is usable: obs + lag days, or the 1st of month m+2 for lag "month+2" (FRED M2)."""
    if lag == "month+2": return add_months(obs, 2)
    return obs + dt.timedelta(int(lag))


_EXTRA_JSON = {}


class ZD:
    """The data object every fn(D, t, h) receives. cut = keep only what was USABLE by that date (Coin Metrics rows by date;
    extra series by availability date). no_lag = injected leak: extra series aligned by observation date instead of availability.
    Attributes as test_planc_trend.Arr (y, X, hgt, H, dsg, last, D) plus P, mvrv, days and series(name)."""
    def __init__(self, cut=None, no_lag=False, cm_path=CM_FILE, extra_path=EXTRA_FILE):
        rows = json.load(open(cm_path))["data"]
        if cut is not None: rows = [r for r in rows if r["time"][:10] <= cut]
        f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False); json.dump({"data": rows}, f); f.close()
        self.D = core.Data(f.name); os.unlink(f.name)
        D = self.D
        self.cut = cut; self.no_lag = no_lag; self.cache = {}
        self.days = D.days; self.last = len(D.days) - 1; self.T = self.last
        self.y = np.array(D.y); self.X = np.array(D.X); self.P = np.array(D.P, float)
        self.hgt = np.array(D.height, float); self.H = np.log10(self.hgt)
        self.dsg = np.array([(d - core.GENESIS).days for d in D.days], float)
        mv = []; last = None
        for v in D.mvrv:
            last = v if v is not None else last; mv.append(np.nan if last is None else last)
        self.mvrv = np.array(mv, float)                       # forward-filled like price
        if extra_path not in _EXTRA_JSON: _EXTRA_JSON[extra_path] = json.load(open(extra_path))
        self._extra = _EXTRA_JSON[extra_path]["series"]
        self.end = self.days[-1]

    def idx(self, d): return (d - self.days[0]).days

    def rows(self, name):
        """[(obs_date, value, usable_date)] of an extra series, keeping only rows usable by the cut (or the data end)."""
        k = ("rows", name)
        if k in self.cache: return self.cache[k]
        s = self._extra[name]; lag = s["avail_lag_days"]; out = []
        for d, v in s["data"]:
            o = dt.date.fromisoformat(d); a = avail_date(o, lag)
            if a <= self.end: out.append((o, float(v), o if self.no_lag else a))
        self.cache[k] = out
        return out

    def series(self, name):
        """Daily array aligned to self.days: the latest value usable on each day (nan before the first). Every series beyond the
        main file's three (PriceUSD, BlkCnt, CapMVRVCur) comes from zoo/data/extra-*.json with its avail lag applied (A1 (b))."""
        k = ("series", name)
        if k in self.cache: return self.cache[k]
        src = sorted((a, v) for o, v, a in self.rows(name))
        out = np.full(len(self.days), np.nan); j = 0; cur = np.nan
        for i, d in enumerate(self.days):
            while j < len(src) and src[j][0] <= d:
                cur = src[j][1]; j += 1
            out[i] = cur
        self.cache[k] = out
        return out


def weekly(D, start=WEEK0, end_incl=False):
    t0 = D.idx(start); return list(range(t0, D.last + (1 if end_incl else 0), 7))


def window_origins(D, w, h=None):
    """Weekly origins of window w (G13 grid for W13, G16 grid otherwise), matured at h if given (t + h <= last)."""
    g = list(range(D.idx(WSTART["W13" if w == "W13" else "W16"]), D.last, 7))
    g = [t for t in g if D.days[t] >= WSTART[w]]
    return [t for t in g if t + h <= D.last] if h is not None else g


# ================================================================ test_planc_trend copies (block / quantile trend machinery)
def qr(x, y, tau):   # from test_planc_trend.py
    N = len(x)
    A = sparse.hstack([sparse.csr_matrix(np.c_[np.ones(N), x]), sparse.eye(N), -sparse.eye(N)]).tocsr()
    c = np.r_[0, 0, tau * np.ones(N), (1 - tau) * np.ones(N)]
    r = linprog(c, A_eq=A, b_eq=y, bounds=[(None, None)] * 2 + [(0, None)] * (2 * N), method="highs")
    assert r.status == 0, r.message
    return float(r.x[0]), float(r.x[1])


def ols(x, y):   # from test_planc_trend.py
    m = len(x); sx, sy, sxx, sxy = x.sum(), y.sum(), (x * x).sum(), (x * y).sum()
    b = (m * sxy - sx * sy) / (m * sxx - sx * sx); return float((sy - b * sx) / m), float(b)


CGRID = np.round(np.arange(1, 201) * 0.005, 6)   # from test_planc_trend.py
ALPHA = 1.25                                      # from test_planc_trend.py (T4 tanh exponent; Winkler alpha is WALPHA)


def S_of(hgt, c): return 1.0 - np.tanh(c * (hgt / 1e5) / 2.0) ** ALPHA   # from test_planc_trend.py


def fit_t4(A, t):   # from test_planc_trend.py
    b0, b1 = qr(A.H[:t + 1], A.y[:t + 1], 0.05)
    x = A.y[:t + 1] - (b0 + b1 * A.H[:t + 1]); h = A.hgt[:t + 1]
    S = 1.0 - np.tanh(np.outer(CGRID, h / 1e5) / 2.0) ** ALPHA          # (grid, N)
    z = np.median(x[None, :] / S, axis=1)
    loss = np.abs(x[None, :] - z[:, None] * S).sum(axis=1)
    j = int(np.argmin(loss))
    return dict(b0=b0, b1=b1, c=float(CGRID[j]), z=float(z[j]), edge=j in (0, len(CGRID) - 1))


def fit(A, v, t):   # from test_planc_trend.py
    """Trend parameters of variant v from indices 0..t only."""
    if v == "T0": a, n = A.D.fit(t); return dict(a=a, b=n)
    if v == "T1": a, b = qr(A.X[:t + 1], A.y[:t + 1], 0.5); return dict(a=a, b=b)
    if v == "T2": a, b = ols(A.H[:t + 1], A.y[:t + 1]); return dict(a=a, b=b)
    if v == "T3": a, b = qr(A.H[:t + 1], A.y[:t + 1], 0.5); return dict(a=a, b=b)
    if v == "T4": return fit_t4(A, t)


def g_in(A, v, p, t):   # from test_planc_trend.py
    if v in ("T0", "T1"): return p["a"] + p["b"] * A.X[:t + 1]
    if v in ("T2", "T3"): return p["a"] + p["b"] * A.H[:t + 1]
    return p["b0"] + p["b1"] * A.H[:t + 1] + p["z"] * S_of(A.hgt[:t + 1], p["c"])


def fut_height(A, t, s, rule):   # from test_planc_trend.py
    if rule == "144": return A.hgt[t] + 144.0 * s
    j = max(0, t - 365); return A.hgt[t] + s * (A.hgt[t] - A.hgt[j]) / 365.0


def g_fut(A, v, p, t, s, rule):   # from test_planc_trend.py
    if v == "T0": return core.trend_at(A.D, p["a"], p["b"], t, s)
    if v == "T1": return p["a"] + p["b"] * math.log10(A.dsg[t] + s)
    h = fut_height(A, t, s, rule)
    if v in ("T2", "T3"): return p["a"] + p["b"] * math.log10(h)
    return p["b0"] + p["b1"] * math.log10(h) + p["z"] * float(S_of(np.array([h]), p["c"])[0])


def forecasts(A, v, p, t, hz, rule):   # from test_planc_trend.py
    """{h: (pull, echo or None)} — f_revert / f_replay(damp=True) machinery on variant v's residuals."""
    e = A.y[:t + 1] - g_in(A, v, p, t); et = e[t]
    s0 = A.D.window_start(t); L = t - s0
    ep = core.epoch_bounds(A.D, t)
    if len(ep) < 2: k = 1.0
    else:
        amp = lambda b: float(e[b[0]:b[1]].max() - e[b[0]:b[1]].min())
        k = min(1.0, max(0.25, amp(ep[-1]) / amp(ep[-2])))
    out = {}
    for h in hz:
        a, b = e[:t + 1 - h], e[h:t + 1]; den = float(a @ a); rho = float(a @ b) / den if den else 0.0
        gf = g_fut(A, v, p, t, h, rule)
        pull = gf + et * rho
        echo = gf + et + k * (e[s0 + h] - e[s0]) if h <= L else None
        out[h] = (pull, echo)
    return out


# ================================================================ memo (pure functions of their input arrays)
_MEMO = {}
_MEMO_NEW = {}
_USED = {}          # model id -> memo keys it read (per-model fit cache files)
_CUR = []           # stack of model ids being evaluated
PROBE = [False]     # True: a memo miss raises MemoMiss instead of fitting (finds the origins a prefetch must fit)


class MemoMiss(Exception):
    pass


def memo_key(tag, arrays, extra=()):
    h = hashlib.sha1(tag.encode())
    for a in arrays: h.update(np.ascontiguousarray(a, dtype=float).tobytes()); h.update(b"|")
    h.update(repr(extra).encode())
    return h.hexdigest()


def memo(tag, func, arrays, extra=()):
    """func(*arrays, *extra), cached by the BYTES of its inputs: a model that slices beyond its origin changes the key, so the
    look-ahead control still sees a fresh, leaked fit; an honest truncated-data call reuses the identical full-data fit."""
    k = memo_key(tag, arrays, extra)
    if _CUR: _USED.setdefault(_CUR[-1], set()).add(k)
    if k not in _MEMO:
        if PROBE[0]: raise MemoMiss(k)
        v = func(*arrays, *extra); _MEMO[k] = v; _MEMO_NEW[k] = v
    return _MEMO[k]


def per_origin(D, key, t, func):
    k = (key, t)
    if k not in D.cache: D.cache[k] = func()
    return D.cache[k]


def qr_fit(x, y, tau): return memo("qr", lambda a, b, c: qr(a, b, c), (x, y), (tau,))


def t4_fit(D, t):
    def f(H, y, hgt):
        class _A: pass
        A = _A(); A.H = H; A.y = y; A.hgt = hgt
        return fit_t4(A, len(y) - 1)
    return memo("t4", f, (D.H[:t + 1], D.y[:t + 1], D.hgt[:t + 1]))


def t2_fit(D, t): return per_origin(D, "T2", t, lambda: fit(D, "T2", t))


# ================================================================ log-periodic power law (the M1 forms in models/LPPL_PERRENOD_M1A.py, M1C.py)
YR = 365.2422
LOG10_YR = math.log10(YR)
R_TIED = 3.5088
W_A = np.round(np.arange(30, 201) / 10.0, 10)        # 3.0, 3.1, ..., 20.0  (171)
W1_C = np.round(np.arange(15, 101) / 5.0, 10)        # 3.0, 3.2, ..., 20.0  (86)
W2_C = np.round(np.arange(40, 121) / 2.0, 10)        # 20.0, 20.5, ..., 60.0 (81)
INF = np.inf
BOUNDS = {"M1a": (np.array([-INF, -INF, -INF, 2.9, -INF]), np.array([INF, INF, INF, 20.1, INF])),
          "M1b": (np.array([-INF] * 6 + [2.9]), np.array([INF] * 6 + [20.1])),
          "M1c": (np.array([-INF, -INF, -INF, 2.9, -INF, -INF, 19.9, -INF]), np.array([INF, INF, INF, 20.1, INF, INF, 60.1, INF]))}
W_IDX = {"M1a": [3], "M1b": [6], "M1c": [3, 6]}
LSQ = dict(method="trf", ftol=1e-12, xtol=1e-12, gtol=1e-12, max_nfev=20000)


def modes(c, p):
    if c == "M1a": return [(p[2], p[3], p[4])]
    if c == "M1b": return [(p[2], p[6], p[3]), (p[4], R_TIED * p[6], p[5])]
    return [(p[2], p[3], p[4]), (p[5], p[6], p[7])]


def curve(c, p, x, u):
    out = p[0] + p[1] * x
    for A, w, ph in modes(c, p): out = out + A * np.cos(w * u + ph)
    return out


def jac(c, p, x, u):
    one = np.ones_like(x)
    if c == "M1a":
        A, w, ph = p[2], p[3], p[4]; th = w * u + ph; s = np.sin(th)
        return np.column_stack([one, x, np.cos(th), -A * s * u, -A * s])
    if c == "M1b":
        A1, ph1, A2, ph2, w = p[2], p[3], p[4], p[5], p[6]
        th1 = w * u + ph1; th2 = R_TIED * w * u + ph2; s1 = np.sin(th1); s2 = np.sin(th2)
        return np.column_stack([one, x, np.cos(th1), -A1 * s1, np.cos(th2), -A2 * s2, -A1 * s1 * u - A2 * s2 * R_TIED * u])
    A1, w1, ph1, A2, w2, ph2 = p[2], p[3], p[4], p[5], p[6], p[7]
    th1 = w1 * u + ph1; th2 = w2 * u + ph2; s1 = np.sin(th1); s2 = np.sin(th2)
    return np.column_stack([one, x, np.cos(th1), -A1 * s1 * u, -A1 * s1, np.cos(th2), -A2 * s2 * u, -A2 * s2])


def a_T(p): return float(p[0] + p[1] * LOG10_YR)


def amp_phase(cc, ss):
    return float(math.hypot(cc, ss)), float(math.atan2(-ss, cc))


def qr_basis(x):
    Q, _ = np.linalg.qr(np.column_stack([np.ones_like(x), x])); return Q


def two_col_sse(Q, yr, C, S, X6=None, y6=None):
    """Exact OLS SSE of y on [basis, C_k, S_k] per row k (Frisch-Waugh on the residualised pair)."""
    Cr = C - (C @ Q) @ Q.T; Sr = S - (S @ Q) @ Q.T
    a11 = (Cr * Cr).sum(1); a12 = (Cr * Sr).sum(1); a22 = (Sr * Sr).sum(1)
    b1 = Cr @ yr; b2 = Sr @ yr; det = a11 * a22 - a12 * a12
    with np.errstate(divide="ignore", invalid="ignore"):
        sse = yr @ yr - (a22 * b1 * b1 - 2 * a12 * b1 * b2 + a11 * b2 * b2) / det
    # numerically rank-deficient pair (w1 = w2 = 20.0: the residualised columns are rounding noise, ~1e-16 of their raw norm)
    bad = (~np.isfinite(sse) | (det <= 1e-10 * a11 * a22)
           | (a11 <= 1e-12 * (C * C).sum(1)) | (a22 <= 1e-12 * (S * S).sum(1)))
    return sse, bad


def grid_a(x, u, y):
    Q = qr_basis(x); yr = y - Q @ (Q.T @ y)
    th = np.outer(W_A, u)
    sse, bad = two_col_sse(Q, yr, np.cos(th), np.sin(th))
    assert not bad.any()
    j = int(np.argmin(sse)); w = float(W_A[j])
    b = np.linalg.lstsq(np.column_stack([np.ones_like(x), x, np.cos(w * u), np.sin(w * u)]), y, rcond=None)[0]
    A, ph = amp_phase(b[2], b[3])
    return j, float(sse[j]), [float(b[0]), float(b[1]), A, w, ph]


def grid_c(x, u, y):
    t = len(y) - 1; idx = np.arange(t, -1, -7)[::-1]           # every 7th day back from t
    xw, uw, yw = x[idx], u[idx], y[idx]; one = np.ones_like(xw)
    th2 = np.outer(W2_C, uw); C2 = np.cos(th2); S2 = np.sin(th2)
    SSE = np.empty((len(W1_C), len(W2_C))); nbad = 0
    for i, w1 in enumerate(W1_C):
        B = np.column_stack([one, xw, np.cos(w1 * uw), np.sin(w1 * uw)])
        Q, _ = np.linalg.qr(B); yr = yw - Q @ (Q.T @ yw)
        sse, bad = two_col_sse(Q, yr, C2, S2)
        for j in np.nonzero(bad)[0]:                           # literal OLS (min-norm lstsq) for a rank-deficient pair
            w2 = W2_C[j]; nbad += 1
            X6 = np.column_stack([B, np.cos(w2 * uw), np.sin(w2 * uw)])
            res = yw - X6 @ np.linalg.lstsq(X6, yw, rcond=None)[0]; sse[j] = res @ res
        SSE[i] = sse
    k = int(np.argmin(SSE)); i, j = divmod(k, len(W2_C)); w1, w2 = float(W1_C[i]), float(W2_C[j])
    X6 = np.column_stack([one, xw, np.cos(w1 * uw), np.sin(w1 * uw), np.cos(w2 * uw), np.sin(w2 * uw)])
    b = np.linalg.lstsq(X6, yw, rcond=None)[0]
    A1, ph1 = amp_phase(b[2], b[3]); A2, ph2 = amp_phase(b[4], b[5])
    return (i, j), float(SSE[i, j]), [float(b[0]), float(b[1]), A1, w1, ph1, A2, w2, ph2]


def refine(c, p0, x, u, y):
    lb, ub = BOUNDS[c]
    r = least_squares(lambda p: curve(c, p, x, u) - y, np.array(p0, float), jac=lambda p: jac(c, p, x, u),
                      bounds=(lb, ub), **LSQ)
    return [float(v) for v in r.x], float(r.fun @ r.fun), int(r.status), int(r.nfev)


def fit_cand(c, x, u, y):   # no M1b grid: M1b is not registered
    x = np.array(x, float); u = np.array(u, float); y = np.array(y, float)   # fresh allocations (repeatable BLAS)
    gi, sse_g, p0 = {"M1a": grid_a, "M1c": grid_c}[c](x, u, y)
    p, sse, status, nfev = refine(c, p0, x, u, y)
    lb, ub = BOUNDS[c]
    bound = any(abs(p[i] - lb[i]) < 1e-6 or abs(p[i] - ub[i]) < 1e-6 for i in W_IDX[c])
    if c == "M1c": edge = gi[0] in (0, len(W1_C) - 1) or gi[1] in (0, len(W2_C) - 1); gi = list(gi)
    else: edge = gi in (0, len(W_A) - 1)
    ws = [p[i] for i in W_IDX[c]]
    return dict(p=p, aT=a_T(p), sse=sse, sse_grid=sse_g, grid=gi, grid_edge=bool(edge), bound=bool(bound),
                status=status, nfev=nfev, p0=p0, w=ws, w_low=min(ws), n_obs=len(y))


def m_line(c, p, dsg_t, s):
    """Forecast log10 price at origin + s days; dsg_t = integer days since genesis at the origin (as core.trend_at)."""
    d = int(dsg_t) + s
    return float(curve(c, p, math.log10(d), math.log(d / YR)))


def lppl_fit(D, c, t):
    x = D.X[:t + 1]; u = np.log(D.dsg[:t + 1] / YR); y = D.y[:t + 1]
    return memo("lppl-" + c, lambda a, b, d: fit_cand(c, a, b, d), (x, u, y))


# ================================================================ test_nearterm copies (EWMA sigma, Winkler, calendar trend pull)
def q_floor(sorted_pool, p):   # from test_nearterm.py
    """Index floor(p*(N-1)) on the sorted pool."""
    return float(sorted_pool[int(p * (len(sorted_pool) - 1))])


def winkler(L, U, y): return (U - L) + (2 / WALPHA) * (max(L - y, 0.0) + max(y - U, 0.0))   # from test_nearterm.py (ALPHA renamed WALPHA)


def sigma(D):
    """EWMA sigma of daily log10 returns — adapted from test_nearterm.build (its sigma lines, same expressions in the same order;
    cached as an array)."""
    if "sig" in D.cache: return D.cache["sig"]
    T = len(D.days) - 1
    # EWMA sigma of daily log10 returns, seeded with the variance of the first 30 returns (r_1..r_30), one sequential pass
    r = [D.y[i] - D.y[i - 1] for i in range(1, T + 1)]          # r[i-1] = return on day i
    first = r[:30]; mu = sum(first) / 30.0
    sig2 = [None] * (T + 1); sig2[30] = sum((v - mu) ** 2 for v in first) / 30.0
    for i in range(31, T + 1):
        sig2[i] = LAM * sig2[i - 1] + (1 - LAM) * r[i - 1] ** 2
    sig = [None if v is None else math.sqrt(v) for v in sig2]
    D.cache["sig"] = np.array([np.nan if v is None else v for v in sig], float)
    return D.cache["sig"]


def pull_points(D, HS=(1, 7, 30, 90)):
    """Calendar trend pull (= core.f_revert by prefix sums) at every daily origin from 2011-01-01 — adapted from
    test_nearterm.build (its N6 / rho lines: same expressions, same HS list, same order, so every float operation is the same;
    core calls take D.D, and the points are arrays)."""
    if "pull" in D.cache: return D.cache["pull"]
    HS = list(HS)
    T = len(D.days) - 1; u0 = D.idx(POOL0)
    Y = np.array(D.y, dtype=float); X = np.array(D.X, dtype=float)
    PA = np.cumsum(Y).tolist(); PB = np.cumsum(X).tolist()
    LAG = {}
    for h in [0] + HS:
        LAG[h] = tuple(np.cumsum(p).tolist() for p in (Y[:T + 1 - h] * Y[h:], Y[:T + 1 - h] * X[h:], X[:T + 1 - h] * Y[h:], X[:T + 1 - h] * X[h:]))

    def rho(t, h, a, n):
        """= core.f_revert's sum(e_i e_{i+h}) / sum(e_i^2) over i = 0..t-h, expanded into prefix sums."""
        k = t - h; m = k + 1
        AA, AB, BA, BB = LAG[h]; AA0, AB0, BA0, BB0 = LAG[0]
        SA0, SB0 = PA[k], PB[k]
        SAh = PA[t] - PA[h - 1]; SBh = PB[t] - PB[h - 1]
        num = AA[k] - a * SA0 - n * AB[k] - a * SAh + a * a * m + a * n * SBh - n * BA[k] + a * n * SB0 + n * n * BB[k]
        den = AA0[k] - 2 * a * SA0 - 2 * n * AB0[k] + a * a * m + 2 * a * n * SB0 + n * n * BB0[k]
        return num / den

    pts = {h: np.full(T + 1, np.nan) for h in HS}
    for t in range(u0, T + 1):
        a, n = D.D.fit(t)
        e_t = core.resid(D.D, a, n, t)
        for h in HS:
            pl = core.trend_at(D.D, a, n, t, h) + e_t * rho(t, h, a, n)
            pts[h][t] = pl
    D.cache["pull"] = pts
    return pts


# ================================================================ test_horizons copies (scores, bootstrap)
def score(e):   # from test_horizons.py
    e = np.asarray(e); ae = np.abs(e)
    return dict(n=len(e), med_abs=float(np.median(ae)), miss=float(10 ** np.median(ae)), bias=float(10 ** np.median(e)), high=float((e > 0).mean()))


# ================================================================ issuance schedule (S2F / S2I / Metcalfe supply projection)
def supply_at_height(Hb):
    """Cumulative coins issued by block height Hb (protocol schedule: 50 BTC, halving every 210,000 blocks; genesis excluded,
    as Coin Metrics' SplyCur, which starts at 0 on 2009-01-03). Exact integer-satoshi arithmetic is not needed here."""
    Hb = float(Hb); s = 0.0; era = 0; sub = 50.0
    while Hb > 0 and sub > 0:
        n = min(Hb, 210000.0); s += n * sub; Hb -= n; era += 1; sub = 50.0 / (2 ** era)
    return s


def supply_fut(D, t, s):
    """SplyCur projected s days ahead: SplyCur_t + schedule issuance over the next 144*s blocks (the 144 rule of B_LINE)."""
    sp = D.series("SplyCur")[t]
    if not np.isfinite(sp): return None
    return sp + supply_at_height(D.hgt[t] + 144.0 * s) - supply_at_height(D.hgt[t])


def sma(x, n):
    """Trailing SMA via prefix sums: causal, and bit-identical on a shared prefix."""
    x = np.asarray(x, float); c = np.concatenate([[0.0], np.cumsum(x)]); out = np.full(len(x), np.nan)
    if len(x) >= n: out[n - 1:] = (c[n:] - c[:-n]) / n
    return out


def ffill_daily(m, d_end):
    """{date: v} -> {date: v} on every day from min(m) to d_end, forward-filled."""
    out = {}; d = min(m); last = None
    while d <= d_end:
        last = m.get(d, last); out[d] = last; d += dt.timedelta(1)
    return out


def full_daily(D, name):
    """(dates, values) of a series forward-filled on every day from its own first observation to the data end (lag applied)."""
    k = ("full", name)
    if k in D.cache: return D.cache[k]
    m = {a: v for o, v, a in D.rows(name)}
    hrd = ffill_daily(m, D.end); hd = sorted(hrd)
    D.cache[k] = (hd, np.array([hrd[d] for d in hd], float))
    return D.cache[k]


def on_days(D, dates, vals):
    pos = {d: k for k, d in enumerate(dates)}
    return np.array([vals[pos[d]] if d in pos else np.nan for d in D.days], float)


# ================================================================ model loading
def load_model(mid):
    p = os.path.join(MODELS_DIR, mid + ".py")
    spec = importlib.util.spec_from_file_location("zoo_model_" + mid, p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    m.PATH = p
    return m


def model_ids():
    return sorted(f[:-3] for f in os.listdir(MODELS_DIR) if f.endswith(".py") and not f.startswith("_"))


# ================================================================ shipped models (control rows; reproduce the stored tests)
def shipped_point(D, h, t):
    """Point (log10) of the shipped model at length h from origin t, data <= t only."""
    m = SHIPPED[h]
    if m == "RW_VOL": return float(D.y[t])
    if m == "PULL_VOL":
        v = pull_points(D)[h][t]; return None if not np.isfinite(v) else float(v)
    if m == "B_LINE":
        return float(g_fut(D, "T2", t2_fit(D, t), t, h, "144"))
    if m == "B_ENS":
        return b_ens(D, t, h)
    raise ValueError(m)


def b_ens(D, t, h):
    """test_horizons forecasts_at B-ENS: mean of block pull and its damped echo (T2, rule 144), >= 365 residual pairs at lag h."""
    def f():
        if t + 1 - h < MIN_PAIRS: return None
        bp, be = forecasts(D, "T2", t2_fit(D, t), t, [h], "144")[h]
        return (bp + be) / 2 if (bp is not None and be is not None) else None
    return per_origin(D, ("B_ENS", h), t, f)


# ================================================================ the generic rules
class Model:
    """A registered model as the harness sees it: metadata + point(D, t, h) + band(D, t, h) for h <= 90."""
    def __init__(self, mid, meta, point, band_kind="rule", grid="daily", band_fn=None):
        self.id = mid; self.meta = meta; self._point = point; self.band_kind = band_kind; self.grid = grid; self._band = band_fn

    def point(self, D, t, h):
        _CUR.append(self.id)
        try:
            v = self._point(D, t, h)
        finally:
            _CUR.pop()
        return None if v is None or not np.isfinite(v) else float(v)


def pool_grid(D, grid, h):
    """Pool origins u for the band rule: daily from 2011-01-01, or the weekly grid from 2011-01-02 (nonlinear fits)."""
    if grid == "weekly": return list(range(D.idx(WEEK0), D.last + 1, 7))
    return list(range(D.idx(POOL0), D.last + 1))


def z_pool_arrays(D, model, h, grid=None, pts=None):
    """(u array, z array) over the pool grid for this model at h: z = (y_{u+h} - point_u)/(sigma_u sqrt h), u + h <= data end."""
    k = ("zpool", model.id, h)
    if k in D.cache: return D.cache[k]
    sig = sigma(D); rt = math.sqrt(h); us = []; zs = []
    for u in pool_grid(D, grid or model.grid, h):
        if u + h > D.last: break
        p = pts(u) if pts else model.point(D, u, h)
        if p is None or not np.isfinite(sig[u]): continue
        us.append(u); zs.append((D.y[u + h] - p) / (sig[u] * rt))
    D.cache[k] = (np.array(us, int), np.array(zs, float))
    return D.cache[k]


def band_rule(D, model, t, h, leak=False):
    """PROTOCOL § 5 bands at 1-90 d: point + sigma_t sqrt(h) [q10, q90] of the model's own past z (u + h <= t), pool from
    2011-01-01 or the model's first defined origin; < 200 z -> None. leak=True = injected look-ahead: pool members u <= t."""
    p = model.point(D, t, h)
    if p is None: return None
    us, zs = z_pool_arrays(D, model, h)
    hi_u = min(t, D.last - h) if leak else t - h
    pool = np.sort(zs[us <= hi_u])
    if len(pool) < MIN_Z: return None
    s = sigma(D)[t] * math.sqrt(h)
    return (p + s * q_floor(pool, 0.10), p + s * q_floor(pool, 0.90), p)


def interval(D, model, t, h, leak=False):
    """(L, U, point) at h <= 90, or None."""
    if model.band_kind == "rule": return band_rule(D, model, t, h, leak)
    return model._band(D, t, h, leak)


# ---- A-wf / A-fixed: the model's own fn; A-fixed is scored only on origins after `published` (handled in scoring)
OWN_RANGE = ("GARCH_11_T",)                          # A3 (b): the only A-wf entries scored on a range of their own


def from_module(mod):
    meta = mod.META
    rule = meta["rule"]
    if rule == "A-wf" and hasattr(mod, "band"):          # A3 (b): a published predictive distribution states its own 10-90% range at 1-90 d
        if meta["id"] not in OWN_RANGE: raise ValueError(f"{meta['id']} defines band(): a range of its own needs a dated amendment (PROTOCOL.md, A3 (b))")
        return Model(meta["id"], meta, mod.fn, band_kind="own", grid=meta.get("pool_grid", "daily"), band_fn=mod.band)
    if rule in ("A-wf", "A-fixed"):
        return Model(meta["id"], meta, mod.fn, grid=meta.get("pool_grid", "daily"))
    if rule == "B-anchor":
        return Model(meta["id"], meta, b_anchor(meta["id"], mod.anchor), grid="daily")
    if rule == "B-signal":
        return Model(meta["id"], meta, b_signal(meta["id"], mod.signal), grid="daily")
    if rule == "C":
        return Model(meta["id"], meta, lambda D, t, h: float(D.y[t]) if h in NEAR else None, band_kind="own", band_fn=c_band(mod.vol))
    if rule == "R":
        k = meta["r_kind"]
        return Model(meta["id"], meta, r_point(k), band_kind="own", band_fn=r_band(k))
    if rule == "none":
        return Model(meta["id"], meta, lambda D, t, h: None)
    raise ValueError(rule)


# ---- B-anchor
def _expanding_median(r):
    out = np.full(len(r), np.nan); s = []
    for i, v in enumerate(r):
        if np.isfinite(v): bisect.insort(s, float(v))
        if s:
            n = len(s); out[i] = s[n // 2] if n % 2 else 0.5 * (s[n // 2 - 1] + s[n // 2])
    return out


def _banchor_prep(D, mid, anchor, h, leak):
    k = ("banchor", mid, h, leak)
    if k in D.cache: return D.cache[k]
    if ("anchor", mid) not in D.cache:
        A = np.asarray(anchor(D), float)
        la = np.where(A > 0, np.log10(np.where(A > 0, A, 1.0)), np.nan)
        r = D.y - la
        D.cache[("anchor", mid)] = (la, r, _expanding_median(r))
    la, r, m = D.cache[("anchor", mid)]
    if leak:                                    # INJECTED LEAK: m_t = median of r over the WHOLE sample
        m = np.full(len(r), float(np.nanmedian(r)))
    T = D.last
    a = r[:T + 1 - h] - m[:T + 1 - h]; b = r[h:] - m[:T + 1 - h]
    ok = np.isfinite(a) & np.isfinite(b)
    a0 = np.where(ok, a, 0.0); b0 = np.where(ok, b, 0.0)
    S = dict(n=np.cumsum(ok.astype(float)), a=np.cumsum(a0), b=np.cumsum(b0), aa=np.cumsum(a0 * a0), ab=np.cumsum(a0 * b0))
    D.cache[k] = (la, r, m, S)
    return D.cache[k]


def b_anchor(mid, anchor, leak=False):
    """PROTOCOL § 5 B-anchor (h <= 365): forecast = log10 A_t + g_t h + rho_h (r_t - m_t); r = log10(P/A); g_t = trailing-365-day
    log10 growth of A per day; m_t = median r over u <= t; rho_h = OLS slope (with intercept) of (r_{u+h} - m_u) on (r_u - m_u)
    over u + h <= t, >= 365 pairs."""
    def fn(D, t, h):
        if h > DECIDABLE_MAX or t < 365: return None
        la, r, m, S = _banchor_prep(D, mid, anchor, h, leak)
        k = t - h
        if k < 0: return None
        n = S["n"][k]
        if n < MIN_PAIRS: return None
        if not (np.isfinite(la[t]) and np.isfinite(la[t - 365]) and np.isfinite(r[t])): return None
        sa, sb, saa, sab = S["a"][k], S["b"][k], S["aa"][k], S["ab"][k]
        den = n * saa - sa * sa
        if den <= 0: return None
        rho = (n * sab - sa * sb) / den
        g = (la[t] - la[t - 365]) / 365.0
        return float(la[t] + g * h + rho * (r[t] - m[t]))
    fn.leak = leak
    return fn


# ---- B-signal
def shipped_daily(D, h):
    """Shipped point at every daily origin (nan where undefined): the base of B-signal and R fall-backs."""
    k = ("shipped_daily", h)
    if k in D.cache: return D.cache[k]
    out = np.full(D.last + 1, np.nan)
    start = D.idx(POOL0)
    for t in range(start, D.last + 1):
        v = shipped_point(D, h, t)
        if v is not None: out[t] = v
    D.cache[k] = out
    return out


def _expanding_q(x, ps=(0.01, 0.99)):
    out = {p: np.full(len(x), np.nan) for p in ps}; s = []
    for i, v in enumerate(x):
        if np.isfinite(v): bisect.insort(s, float(v))
        if s:
            for p in ps: out[p][i] = q_floor(s, p)
    return out


def _bsignal_prep(D, mid, signal, h, leak):
    k = ("bsignal", mid, h, leak)
    if k in D.cache: return D.cache[k]
    if ("signal", mid) not in D.cache:
        x = np.asarray(signal(D), float)
        D.cache[("signal", mid)] = (x, _expanding_q(x))
    x, qs = D.cache[("signal", mid)]
    S0 = shipped_daily(D, h); T = D.last
    e = np.full(T + 1, np.nan); e[:T + 1 - h] = D.y[h:] - S0[:T + 1 - h]     # actual - shipped (so adding b(x - xbar) corrects)
    ok = np.isfinite(e) & np.isfinite(x)
    x0 = np.where(ok, x, 0.0); e0 = np.where(ok, e, 0.0)
    S = dict(n=np.cumsum(ok.astype(float)), x=np.cumsum(x0), e=np.cumsum(e0), xx=np.cumsum(x0 * x0), xe=np.cumsum(x0 * e0))
    D.cache[k] = (x, qs, S0, S)
    return D.cache[k]


def b_signal(mid, signal, leak=False):
    """PROTOCOL § 5 B-signal (h <= 365): forecast = shipped_t + b (x_t - mean x); b = OLS slope of the shipped model's past h-day
    errors (actual - shipped) on x over u + h <= t (>= 365 pairs); x_t clamped to its past 1st-99th percentile (x over u <= t)."""
    def fn(D, t, h):
        if h > DECIDABLE_MAX: return None
        x, qs, S0, S = _bsignal_prep(D, mid, signal, h, leak)
        if not (np.isfinite(S0[t]) and np.isfinite(x[t])): return None
        k = (D.last - h) if leak else t - h      # INJECTED LEAK: OLS on all pairs with u + h <= data end
        if k < 0: return None
        n = S["n"][k]
        if n < MIN_PAIRS: return None
        sx, se, sxx, sxe = S["x"][k], S["e"][k], S["xx"][k], S["xe"][k]
        den = n * sxx - sx * sx
        if den <= 0: return None
        b = (n * sxe - sx * se) / den; xbar = sx / n
        xc = min(max(x[t], qs[0.01][t]), qs[0.99][t])
        return float(S0[t] + b * (xc - xbar))
    fn.leak = leak
    return fn


# ---- C (DVOL)
def c_band(vol):
    def f(D, t, h, leak=False):
        if h not in NEAR: return None
        v = vol(D)[t]
        if not np.isfinite(v): return None
        w = 1.2815515655446004 * v / 100.0 * math.sqrt(h / 365.0) * ZLN10      # +-1.2816 sigma in ln, converted to log10
        p = float(D.y[t]); return (p - w, p + w, p)
    return f


# ---- R (report-only regime candidates)
def bear_ids(D):
    """Bear id per day (data <= that day): MVRV < 1 spells, a spell starting < 120 days after the previous spell's end joins it."""
    if "bear" in D.cache: return D.cache["bear"]
    ids = np.full(D.last + 1, -1); cur = -1; last_below = None
    for i in range(D.last + 1):
        mv = D.mvrv[i]
        if np.isfinite(mv) and mv < 1:
            if last_below is None or i - last_below > 120: cur += 1     # gap > 120 days -> a new bear
            ids[i] = cur; last_below = i
    D.cache["bear"] = ids
    return ids


R_ASSERTS = {"checked": 0, "max_excess": -10 ** 9}


def _r_check(us, t, h):
    if len(us):
        ex = int(max(us)) + h - t; R_ASSERTS["checked"] += 1; R_ASSERTS["max_excess"] = max(R_ASSERTS["max_excess"], ex)
        assert ex <= 0, f"R pool member beyond the origin: max(u) + h - t = {ex}"


def _r1_pool(D, t, h, leak=False):
    """RW_VOL z pool (daily from 2011-01-01) restricted to past origins in the same MVRV regime as t."""
    if not np.isfinite(D.mvrv[t]): return None, None
    reg = D.mvrv[t] < 1
    k = ("r1z", h)
    if k not in D.cache:
        sig = sigma(D); rt = math.sqrt(h); u0 = D.idx(POOL0); us = np.arange(u0, D.last - h + 1)
        zs = (D.y[us + h] - D.y[us]) / (sig[us] * rt)
        D.cache[k] = (us, zs)
    us, zs = D.cache[k]
    hi_u = (D.last - h) if leak else t - h
    ok = (us <= hi_u) & np.isfinite(D.mvrv[us]) & ((D.mvrv[us] < 1) == reg) & np.isfinite(zs)
    _r_check(us[ok], t, h) if not leak else None
    return reg, (us[ok], zs[ok])


def _enough_bears(D, us):
    b = bear_ids(D)[us]; return len(set(int(v) for v in b if v >= 0)) >= 2


def r_point(kind):
    def fn(D, t, h):
        if h > DECIDABLE_MAX: return None
        iv = r_interval(kind, D, t, h)
        return None if iv is None else iv[2]
    return fn


def r_interval(kind, D, t, h, leak=False):
    if not np.isfinite(D.mvrv[t]): return None
    if kind == "R1":
        reg, pool = _r1_pool(D, t, h, leak)
        us, zs = pool
        if reg and not _enough_bears(D, us): return _shipped_iv(D, t, h)
        if len(zs) < MIN_Z: return _shipped_iv(D, t, h)
        p = float(D.y[t]); zz = np.sort(zs); s = sigma(D)[t] * math.sqrt(h)
        return (p + s * q_floor(zz, 0.10), p + s * q_floor(zz, 0.90), p)
    if kind == "R2":
        if D.mvrv[t] >= 1: return _shipped_iv(D, t, h)
        hi_u = (D.last - h) if leak else t - h
        us = np.arange(0, hi_u + 1)
        us = us[np.isfinite(D.mvrv[us]) & (D.mvrv[us] < 1)]
        if not leak: _r_check(us, t, h)
        if not _enough_bears(D, us): return _shipped_iv(D, t, h)
        ret = np.sort(D.y[us + h] - D.y[us])
        p = float(D.y[t] + np.median(ret))
        return (float(D.y[t] + q_floor(ret, 0.10)), float(D.y[t] + q_floor(ret, 0.90)), p)
    raise ValueError(kind)


_SHIPPED_MODELS = {}


def shipped_model(h):
    """The shipped model at h as a Model (control row)."""
    if h not in _SHIPPED_MODELS:
        _SHIPPED_MODELS[h] = Model("SHIPPED_" + SHIPPED[h], dict(id="SHIPPED_" + SHIPPED[h], rule="shipped"),
                                   lambda D, t, hh, _h=h: shipped_point(D, _h, t) if hh == _h else None)
    return _SHIPPED_MODELS[h]


def _shipped_iv(D, t, h):
    if h in NEAR: return band_rule(D, shipped_model(h), t, h)
    p = shipped_point(D, h, t); return None if p is None else (None, None, p)


def r_band(kind):
    def f(D, t, h, leak=False):
        if h not in NEAR: return None
        iv = r_interval(kind, D, t, h, leak)
        return None if iv is None or iv[0] is None else iv
    return f


# ================================================================ scoring
def origin_score(iv_or_p, y, h):
    """Per-origin loss: 80% Winkler (log10) at 1-90 d from (L, U, p); |point - y| at 180 d+."""
    if h in NEAR:
        L, U, p = iv_or_p; return winkler(L, U, y)
    return abs(iv_or_p - y)


def master_draws(n, h):
    """One draw set per (window, length): test_nearterm.boot_idx / test_horizons.boot_ci construction, seed 20261220."""
    b = min(block(h), n); rng = np.random.default_rng(SEED)
    nb = -(-n // b)
    starts = rng.integers(0, n - b + 1, size=(DRAWS, nb))
    return (starts[:, :, None] + np.arange(b)[None, None, :]).reshape(DRAWS, -1)[:, :n]


def agg(v, h): return float(np.mean(v)) if h in NEAR else float(np.median(v))


def boot_diffs(loss_r, loss_s, mask, IX, h):
    """Bootstrap distribution of agg(rival) - agg(shipped) using the master draws IX, restricted to origins in mask."""
    out = np.empty(len(IX))
    if mask.all():
        if h in NEAR: return (loss_r[IX] - loss_s[IX]).mean(axis=1)
        return np.median(loss_r[IX], axis=1) - np.median(loss_s[IX], axis=1)
    for i, ix in enumerate(IX):
        j = ix[mask[ix]]
        if len(j) == 0: out[i] = np.nan; continue
        out[i] = agg(loss_r[j], h) - agg(loss_s[j], h)
    return out


def bin_of(diff, ci):
    """PROTOCOL § 6: lower (rival score < shipped, whatever its CI) · clearly worse (90% CI excludes 0, rival worse) · tied."""
    if diff < 0: return "lower"
    if ci[0] > 0: return "clearly worse"
    return "tied"


def reality_check(cands, IX, h):
    """White's reality check (max statistic, same draws). cands: list of (n, improvement, boot improvements array) where
    improvement = shipped score - rival score (> 0 = rival better). V = max sqrt(n) I; V*_b = max sqrt(n)(I*_b - I); p = share V* >= V."""
    if not cands: return None
    V = max(math.sqrt(n) * I for n, I, _ in cands)
    Vs = np.full(len(IX), -np.inf)
    for n, I, bI in cands:
        Vs = np.maximum(Vs, math.sqrt(n) * (np.nan_to_num(bI, nan=-np.inf) - I))
    return float(np.mean(Vs >= V))


def kin_counts(rows):
    """rows: dicts with id, kin, bin, counted (bool). Distinct kin and models per bin among counted rows."""
    out = {}
    for b in ("clearly worse", "tied", "lower"):
        rs = [r for r in rows if r["counted"] and r["bin"] == b]
        out[b] = dict(models=sorted(r["id"] for r in rs), kin=sorted(set(r["kin"] for r in rs)))
    return out


# ================================================================ realized-price bears (PROTOCOL § 1 counting rule)
def bear_table(D):
    """Days with CapMVRVCur < 1 per bear (spells < 120 days apart joined), spell lengths, the 18th day below, and multipliers
    90/180/365 days after it. Uses the raw (not forward-filled) MVRV values of the Coin Metrics file."""
    raw = [v for v in D.D.mvrv]
    spells = []; i = 0; n = len(raw)
    while i < n:
        if raw[i] is not None and raw[i] < 1:
            j = i
            while j + 1 < n and raw[j + 1] is not None and raw[j + 1] < 1: j += 1
            spells.append([i, j]); i = j + 1
        else: i += 1
    bears = []
    for s in spells:
        if bears and s[0] - bears[-1][-1][1] < 120: bears[-1].append(s)
        else: bears.append([s])
    out = []
    for b in bears:
        days_below = [k for s in b for k in range(s[0], s[1] + 1)]
        d18 = days_below[17] if len(days_below) >= 18 else None
        mult = {}
        for h in (90, 180, 365):
            mult[h] = (float(D.P[d18 + h] / D.P[d18]) if d18 is not None and d18 + h <= D.last else None)
        out.append(dict(first=str(D.days[b[0][0]]), last=str(D.days[b[-1][1]]), days=len(days_below),
                        spells=[s[1] - s[0] + 1 for s in b], day18=str(D.days[d18]) if d18 is not None else None, mult=mult))
    return out
