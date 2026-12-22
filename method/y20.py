"""20-year forecast — spec frozen in PREREG-20y-2026-12-21.md (beside this file). Errors log10, forecast - actual (as test_horizons).
Run: python3 y20.py <coinmetrics-btc-2026-12-19.json from get_data.py>
Controls C0-C8 always run. Matched-set percentiles, medians, refit spread and the published range print ONLY when the PREREG file's
sha256 equals FROZEN_SHA (set once, after the PREREG hash was published). Writes data/y20/results.json when unlocked."""
import sys, os, json, math, hashlib, random, statistics, datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import core
import test_planc_trend as PT
from test_horizons import q_low, anniv

MAIN = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "data/coinmetrics-btc-2026-12-19.json")
DATA_SHA = "56c4341b3c6adbd82cc6f512fa24ef920a81fb7a84961dce24e99c1d2d3ff609"
PREREG = os.path.join(HERE, "PREREG-20y-2026-12-21.md")
FROZEN_SHA = "0b94f55b8b72ffea8d36fcc8b721d06ea5c82a54228103813d188f89a6984655"   # PREREG-20y sha256, published at github.com/geokao/bitcoin method/ 2026-12-21
STORED = os.path.join(HERE, "data/horizons/results.json")
OUT = os.path.join(HERE, "data/y20/results.json")
HZG = [365, 730, 1095, 1461, 1826, 2557, 3652]
G13 = dt.date(2013, 1, 6); R19 = dt.date(2019, 1, 6)
LO_M, HI_M = 0.70, 1.30; MIN_ORIG = 104; DEEP = -0.25; DEEP_MIN = 52; INFL = 0.025
GOLD_USD = 30.0e12           # World Gold Council, above-ground stock end-Q3 2026: 224,200 t, US$30.0tn (page dated 2026-11-03)
CTRL_POINT = 7_074_770       # PREREG-horizons run on the 2026-12-19 file
CTRL_10Y = (0.3084, 1.1830)  # page's 10-year multipliers
CTRL_REF = dict(e=0.2745, dx=0.3165, r=1.2179); CTRL_N = dict(S_e=738, S_dx=664, S_r=513)
MATCHED = ("S_e", "S_dx", "S_r")


def supply_at(height):
    s, r, left = 0.0, 50.0, float(height)
    while left > 0 and r > 1e-8:
        b = min(core.EPOCH_BLOCKS, left); s += b * r; left -= b; r /= 2
    return s


def keep(v, refv): return LO_M * refv <= v <= HI_M * refv


def main():
    V = []
    dsha = hashlib.sha256(open(MAIN, "rb").read()).hexdigest()
    assert dsha == DATA_SHA, f"C0 data sha {dsha} != {DATA_SHA}"
    V.append(f"VERIFIED C0: data sha256 {dsha[:16]}… = PREREG § 2")
    sha = hashlib.sha256(open(PREREG, "rb").read()).hexdigest()
    unlocked = FROZEN_SHA is not None and sha == FROZEN_SHA
    A = PT.get(MAIN); D = A.D; TN = A.last; today = D.days[TN]
    H0 = A.hgt[0]; d0 = D.days[0]
    h20 = (anniv(today, 20) - today).days
    fits = {}
    def p_at(t):
        if t not in fits: fits[t] = PT.fit(A, "T2", t)
        return fits[t]
    def bl(t, s): return PT.g_fut(A, "T2", p_at(t), t, s, "144")
    def met(t, h):
        dx = math.log10((A.hgt[t] + 144.0 * h) / A.hgt[t])
        return dict(e=dx / math.log10(A.hgt[t] / H0), dx=dx, r=h / (D.days[t] - d0).days)
    ref = met(TN, h20)
    v20 = bl(TN, h20); point = 10 ** v20
    V.append(f"data last {today} price ${D.P[TN]:,.2f} · h20 {h20} d → {today + dt.timedelta(h20)} · e {ref['e']:.4f} dx {ref['dx']:.4f} r {ref['r']:.4f}")
    assert abs(point - CTRL_POINT) < 1, point
    V.append(f"VERIFIED C1: B-LINE {h20} d = ${point:,.2f} vs ${CTRL_POINT:,} → |diff| {abs(point - CTRL_POINT):.2f} < 1")

    org = list(range(D.idx(G13), TN + 1, 7))
    pairs = []
    for t in org:
        for h in HZG:
            if t + h > TN: continue
            pairs.append(dict(t=t, h=h, err=bl(t, h) - A.y[t + h], gap=A.y[t] - bl(t, 0), **met(t, h)))
    def sel(key, P=pairs): return [p for p in P if keep(p[key], ref[key])]
    S = {"S_e": sel("e"), "S_dx": sel("dx"), "S_r": sel("r"), "S_10": [p for p in pairs if p["h"] == 3652]}

    # C8 reference values and counts (independent count before freezing)
    assert all(abs(round(ref[k], 4) - v) < 1e-9 for k, v in CTRL_REF.items()), ref
    assert all(len(S[k]) == v for k, v in CTRL_N.items()), {k: len(S[k]) for k in CTRL_N}
    V.append(f"VERIFIED C8: e/dx/r {CTRL_REF} and n {CTRL_N} reproduced")

    # C2 stored errors at every stored h
    st = json.load(open(STORED))["horizons"]
    per_h = {}
    for h in (730, 1095, 1826, 2557, 3652):
        ref_e = dict(st[str(h)]["errors"]["B-LINE"]); mine = {str(D.days[p["t"]]): p["err"] for p in pairs if p["h"] == h}
        assert set(mine) <= set(ref_e) and mine, h
        mx = max(abs(mine[d] - ref_e[d]) for d in mine); assert mx == 0, (h, mx); per_h[h] = len(mine)
    V.append(f"VERIFIED C2: pair errors vs stored B-LINE errors, max |diff| 0 at every h → n per h {per_h}")

    # C3 look-ahead + leak
    rnd = random.Random(20261221)
    um = list({(p["t"], p["h"]): p for k in MATCHED for p in S[k]}.values())
    u1461 = [p for p in um if p["h"] == 1461]
    samp = rnd.sample(u1461, 15) + rnd.sample([p for p in um if p["h"] != 1461], 45)
    fixed = {D.idx(dt.date(*x)) for x in [(2013, 6, 30), (2016, 7, 10), (2018, 12, 16)]}
    samp += [next(p for p in pairs if p["t"] == t) for t in sorted(fixed)]
    worst = moved = 0
    for p in samp:
        At = PT.truncated(MAIN, str(D.days[p["t"]])); tt = At.last; assert At.D.days[tt] == D.days[p["t"]]
        f_tr = PT.g_fut(At, "T2", PT.fit(At, "T2", tt), tt, p["h"], "144")
        worst = max(worst, abs(f_tr - bl(p["t"], p["h"])))
        moved += abs(PT.g_fut(A, "T2", PT.fit(A, "T2", TN), p["t"], p["h"], "144") - bl(p["t"], p["h"])) > 1e-9
    assert worst == 0 and moved == len(samp), (worst, moved)
    V.append(f"VERIFIED C3: {len(samp)} pairs ({sum(p['h'] == 1461 for p in samp)} at 1461 d) truncated vs full → max |diff| {worst}; leak moved {moved}/{len(samp)}")

    # C4 matcher edges
    for k in ("e", "dx", "r"):
        kept = [m for m in (1.00, 0.70, 1.30, 0.69, 1.31) if keep(ref[k] * m, ref[k])]
        assert kept == [1.00, 0.70, 1.30], (k, kept)
    V.append("VERIFIED C4: for e, dx, r: 1.00×/0.70×/1.30× kept, 0.69×/1.31× dropped")

    def stats(P):
        if not P: return None
        es = sorted(p["err"] for p in P)
        outs = sorted(D.days[p["t"] + p["h"]] for p in P); ors = sorted(D.days[p["t"]] for p in P)
        mh = statistics.median([p["h"] for p in P])
        return dict(n=len(P), origins=len({p["t"] for p in P}), hs=sorted({p["h"] for p in P}), origin_first=str(ors[0]),
                    origin_last=str(ors[-1]), out_first=str(outs[0]), out_last=str(outs[-1]),
                    out_span=(outs[-1] - outs[0]).days, max_h=max(p["h"] for p in P),
                    epochs=len({sum(o >= hv for hv in core.HALVINGS) for o in outs}),
                    stretches=(outs[-1] - ors[0]).days / mh, q10=q_low(es, 0.10), q90=q_low(es, 0.90),
                    median=q_low(es, 0.50), high=sum(e > 0 for e in es) / len(es),
                    own_range=[point * 10 ** (-q_low(es, 0.90)), point * 10 ** (-q_low(es, 0.10))])
    def survives(s): return s is not None and s["origins"] >= MIN_ORIG and s["out_span"] >= s["max_h"]
    def union(R):
        live = {k: v for k, v in R.items() if k == "S_10" or survives(v)}   # S_10 = published 10-year band, never dropped
        if not any(k in live for k in MATCHED): return None
        lo_k = max(live, key=lambda k: live[k]["q90"]); hi_k = min(live, key=lambda k: live[k]["q10"])
        return dict(q10=live[hi_k]["q10"], q90=live[lo_k]["q90"], used=sorted(live), dropped=sorted(set(R) - set(live)),
                    lo_set=lo_k, hi_set=hi_k)

    R = {k: stats(v) for k, v in S.items()}
    U = union(R)
    # C5 wider planted set widens; C6 drop rule; C7 S_10 alone
    big = dict(origins=MIN_ORIG, out_span=9999, max_h=1, q10=U["q10"], q90=U["q90"] + 0.1)
    assert union({**R, "PLANT": big})["q90"] > U["q90"]
    small = dict(big, origins=MIN_ORIG - 1)
    assert not survives(small) and union({"S_e": small, "S_dx": small, "S_r": small, "S_10": R["S_10"]}) is None
    s10 = R["S_10"]; m10 = (10 ** (-s10["q90"]), 10 ** (-s10["q10"]))
    assert abs(m10[0] - CTRL_10Y[0]) < 5e-5 and abs(m10[1] - CTRL_10Y[1]) < 5e-5, m10
    V.append(f"VERIFIED C5: planted wider set widens the union · C6: a 103-origin set is dropped; all-small → untested · "
             f"C7: S_10 alone ×{m10[0]:.4f}–×{m10[1]:.4f} = page's 10-year multipliers")
    for k in S:
        r_ = R[k]; V.append(f"{k}: n {r_['n']} · origins {r_['origins']} ({r_['origin_first']}→{r_['origin_last']}) · h {r_['hs']} · "
                            f"outcomes {r_['out_first']}→{r_['out_last']} · epochs {r_['epochs']} · stretches {r_['stretches']:.2f} · in union {k == 'S_10' or survives(r_)}")
    if not unlocked:
        V.append(f"LOCKED: PREREG sha {sha[:16]} vs FROZEN_SHA {FROZEN_SHA} — no error, percentile, median or price bound printed")
        print("\n".join(V)); return

    lo, hi = point * 10 ** (-U["q90"]), point * 10 ** (-U["q10"])
    mid = stats(um)
    tgt_h = A.hgt[TN] + 144.0 * h20
    def refit(start):
        d = sorted(p_at(t)["a"] + p_at(t)["b"] * math.log10(tgt_h) - v20 for t in range(D.idx(start), TN + 1, 7))
        return dict(n=len(d), lo=point * 10 ** q_low(d, 0.10), hi=point * 10 ** q_low(d, 0.90))
    deep = {}
    for k in MATCHED:
        P = [p for p in S[k] if p["gap"] <= DEEP]
        deep[k] = dict(n=len(P), origins=len({p["t"] for p in P}),
                       median=(q_low(sorted(p["err"] for p in P), 0.50) if len(P) >= DEEP_MIN else "too few"))
    gap_now = A.y[TN] - bl(TN, 0); sup = supply_at(tgt_h); deflate = (1 + INFL) ** 20
    res = dict(prereg_sha=sha, data_sha=dsha, data_end=str(today), h=h20, date=str(today + dt.timedelta(h20)), model="B_LINE",
               point=point, lo=lo, hi=hi, band_log10=[-U["q90"], -U["q10"]], union=U, ref=ref, sets=R,
               matched_middle=dict(value=point * 10 ** (-mid["median"]), high=mid["high"], n=mid["n"], origins=mid["origins"],
                                   stretches=mid["stretches"], hs=mid["hs"], origin_first=mid["origin_first"], origin_last=mid["origin_last"]),
               refit={"2019": refit(R19), "2013": refit(G13)}, deep_gap=deep, gap_now=gap_now, never_closes=point * 10 ** gap_now,
               supply_target=sup, target_height=tgt_h, gold_usd=GOLD_USD,
               gold_multiple={k: v * sup / GOLD_USD for k, v in (("lo", lo), ("point", point), ("hi", hi))},
               gold_multiple_today_dollars={k: v * sup / deflate / GOLD_USD for k, v in (("lo", lo), ("point", point), ("hi", hi))},
               today_dollars={k: v / deflate for k, v in (("lo", lo), ("point", point), ("hi", hi))}, inflation=INFL, verified=V)
    os.makedirs(os.path.dirname(OUT), exist_ok=True); json.dump(res, open(OUT, "w"), indent=1, default=str)
    V.append(f"RANGE ${lo:,.0f} – ${hi:,.0f} (lo set {U['lo_set']}, hi set {U['hi_set']}; used {U['used']}, dropped {U['dropped']}) · "
             f"point ${point:,.0f} · matched middle ${res['matched_middle']['value']:,.0f} (high {mid['high']:.0%}, stretches {mid['stretches']:.2f})")
    print("\n".join(V))


if __name__ == "__main__":
    main()
