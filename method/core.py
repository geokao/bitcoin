"""BTC cycle forecaster core — pure Python, walk-forward safe (every fit uses data <= origin only)."""
import json, math, datetime as dt

GENESIS = dt.date(2009, 1, 3)
HALVINGS = [dt.date(2012, 11, 28), dt.date(2016, 7, 9), dt.date(2020, 5, 11), dt.date(2024, 4, 20)]
EPOCH_BLOCKS = 210_000


class Data:
    def __init__(self, cm_json):
        rows = json.load(open(cm_json))["data"]
        cum = 0; cum_by_day = {}; px = {}; mvrv = {}
        for r in rows:
            d = dt.date.fromisoformat(r["time"][:10])
            cum += int(r["BlkCnt"] or 0); cum_by_day[d] = cum
            if r["PriceUSD"]: px[d] = float(r["PriceUSD"])
            if r.get("CapMVRVCur"): mvrv[d] = float(r["CapMVRVCur"])
        self.day0 = min(px); self.day1 = max(px)
        n = (self.day1 - self.day0).days + 1
        self.days = [self.day0 + dt.timedelta(i) for i in range(n)]
        last = None; self.P = []
        for d in self.days:
            last = px.get(d, last); self.P.append(last)
        self.y = [math.log10(p) for p in self.P]
        self.X = [math.log10((d - GENESIS).days) for d in self.days]
        self.height = [cum_by_day[d] for d in self.days]
        self.mvrv = [mvrv.get(d) for d in self.days]
        # prefix sums for O(1) OLS fits on [0, t]
        self.Sx = []; self.Sy = []; self.Sxx = []; self.Sxy = []
        sx = sy = sxx = sxy = 0.0
        for x, y in zip(self.X, self.y):
            sx += x; sy += y; sxx += x * x; sxy += x * y
            self.Sx.append(sx); self.Sy.append(sy); self.Sxx.append(sxx); self.Sxy.append(sxy)

    def idx(self, d): return (d - self.day0).days

    def fit(self, t):
        """OLS log10 P = a + n log10(days since genesis), on indices 0..t."""
        m = t + 1
        sx, sy, sxx, sxy = self.Sx[t], self.Sy[t], self.Sxx[t], self.Sxy[t]
        n = (m * sxy - sx * sy) / (m * sxx - sx * sx); a = (sy - n * sx) / m
        return a, n

    def window_start(self, t):
        """Bitbo's window: the index s0 such that blocks mined in (s0, t] first reach 210,000."""
        target = self.height[t] - EPOCH_BLOCKS
        lo, hi = 0, t
        while lo < hi:  # last index with height <= target
            mid = (lo + hi + 1) // 2
            if self.height[mid] <= target: lo = mid
            else: hi = mid - 1
        return lo + 1  # first day after the target height (matches Bitbo on 7/7 dates)


def resid(D, a, n, i): return D.y[i] - (a + n * D.X[i])


def trend_at(D, a, n, t, s):
    days = (D.days[t] - GENESIS).days + s
    return a + n * math.log10(days)


def epoch_bounds(D, t):
    """Completed halving epochs (start_idx, end_idx) fully before t, using data from day0."""
    edges = [D.day0] + HALVINGS
    out = []
    for e0, e1 in zip(edges, edges[1:]):
        i0, i1 = max(0, D.idx(e0)), D.idx(e1)
        if i1 <= t: out.append((i0, i1))
    return out


def damping(D, a, n, t, lo=0.25, hi=1.0):
    """k = residual amplitude (max-min) of the last completed epoch / the one before, under the fit at t."""
    ep = epoch_bounds(D, t)
    if len(ep) < 2: return 1.0
    def amp(b):
        r = [resid(D, a, n, i) for i in range(b[0], b[1])]
        return max(r) - min(r)
    k = amp(ep[-1]) / amp(ep[-2])
    return min(hi, max(lo, k))


# ---------- forecasters: each returns a function s -> forecast log10 price at t+s (s >= 1) ----------
def f_naive(D, t):
    y = D.y[t]; return lambda s: y

def f_bitbo(D, t):
    s0 = D.window_start(t); y = D.y[t]; L = t - s0
    return lambda s: y + (D.y[s0 + s] - D.y[s0]) if s <= L else None

def f_trend(D, t):
    a, n = D.fit(t); return lambda s: trend_at(D, a, n, t, s)

def f_replay(D, t, damp=True):
    """Cycle repeat on the power-law RESIDUAL, shrunk by k (how much each cycle has shrunk)."""
    a, n = D.fit(t); s0 = D.window_start(t); L = t - s0
    k = damping(D, a, n, t) if damp else 1.0
    e_t = resid(D, a, n, t); e_s0 = resid(D, a, n, s0)
    def f(s):
        if s > L: return None
        return trend_at(D, a, n, t, s) + e_t + k * (resid(D, a, n, s0 + s) - e_s0)
    f.k = k; f.L = L; f.a = a; f.n = n
    return f

def f_revert(D, t, horizons):
    """Power-law oscillator: residual decays toward 0 at the rate seen so far (per-horizon regression through 0)."""
    a, n = D.fit(t)
    e = [resid(D, a, n, i) for i in range(t + 1)]
    rho = {}
    for h in horizons:
        num = sum(e[i] * e[i + h] for i in range(0, t + 1 - h)); den = sum(e[i] * e[i] for i in range(0, t + 1 - h))
        rho[h] = num / den if den else 0.0
    e_t = e[t]
    def f(s):
        r = rho.get(s)
        if r is None: return None
        return trend_at(D, a, n, t, s) + e_t * r
    return f


_W = {}
def W(D, i):
    if i not in _W: _W[i] = D.window_start(i)
    return _W[i]


def cao_coefs(D, a, n, t, e, horizons, step=7):
    """Learn, from history up to t only, how much of the residual's h-day change came from
    (alpha) pulling back toward the trend and (beta) repeating last cycle's move at the same point."""
    coef = {}
    for h in horizons:
        s11 = s12 = s22 = s1y = s2y = 0.0; cnt = 0
        for u in range(t - h, -1, -step):
            s0 = W(D, u)
            if s0 <= 0: break
            x1 = e[u]; x2 = e[s0 + h] - e[s0]; yv = e[u + h] - e[u]
            s11 += x1 * x1; s12 += x1 * x2; s22 += x2 * x2; s1y += x1 * yv; s2y += x2 * yv; cnt += 1
        det = s11 * s22 - s12 * s12
        if cnt < 20 or det <= 0: coef[h] = (0.0, 0.0, cnt); continue
        al = (s22 * s1y - s12 * s2y) / det; be = (s11 * s2y - s12 * s1y) / det
        coef[h] = (min(0.0, max(-1.0, al)), min(1.0, max(0.0, be)), cnt)
    return coef


def f_cao(D, t, horizons):
    """Cycle-aware oscillator: trend + residual*(1+alpha_h) + beta_h * (last cycle's residual move)."""
    a, n = D.fit(t)
    e = [resid(D, a, n, i) for i in range(t + 1)]
    coef = cao_coefs(D, a, n, t, e, horizons)
    s0 = W(D, t); L = t - s0; e_t = e[t]
    def f(s):
        c = coef.get(s)
        if c is None or s > L: return None
        al, be, _ = c
        return trend_at(D, a, n, t, s) + e_t * (1 + al) + be * (e[s0 + s] - e[s0])
    f.coef = coef
    return f


def f_mvrv(D, t, horizons, step=7):
    """Valuation model: h-day log return regressed on log MVRV, history up to t only."""
    coef = {}
    for h in horizons:
        xs = []; ys = []
        for u in range(t - h, -1, -step):
            m = D.mvrv[u]
            if m is None or m <= 0: continue
            xs.append(math.log10(m)); ys.append(D.y[u + h] - D.y[u])
        if len(xs) < 30: coef[h] = None; continue
        mx = sum(xs) / len(xs); my = sum(ys) / len(ys)
        sxx = sum((v - mx) ** 2 for v in xs); sxy = sum((v - mx) * (w - my) for v, w in zip(xs, ys))
        d = sxy / sxx; coef[h] = (my - d * mx, d)
    y = D.y[t]; m = D.mvrv[t]; lm = math.log10(m) if m else None
    def f(s):
        c = coef.get(s)
        if c is None or lm is None: return None
        return y + c[0] + c[1] * lm
    f.coef = coef
    return f
