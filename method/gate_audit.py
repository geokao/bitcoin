"""gate_audit.py: how strict the zoo's frozen replacement bar is, measured from the zoo's own per-date losses (report only;
it decides nothing and changes no rule). Written 2026-12-21, after the scoring, when an independent review found that the
bar's reality check is diluted by the far-worse counted rivals. The page's rebuild notes print what this file measures.

Reads zoo/results.json and zoo/cache/fc-<ID>-*.json (one per counted rival, written by zoo/run.py), and recomputes the
shipped method's per-date losses with zoo/run.py's own functions on the zoo's own draws. Writes gate_audit.json beside this
file. zoo/ = beside this file (public repo: method/zoo) or one level up. Run after `python3 zoo/run.py`.

Per decided length (1 day to 1 year), over the counted rivals of results.json:
  p_full      White's reality check, exactly as zoo/common.py reality_check (control: must equal results.json, or this stops)
  lead_needed the smallest lead I = (shipped score - rival score) that gives p < 0.05 to a rival scored on every test date:
              q95(V*) / sqrt(n), V*_b = max over the counted rivals of sqrt(n_k)(I*_kb - I_k), q95 = the 95th percentile
              (numpy method "higher"), n = all test dates; the new rival's own term is left out of V*
  shipped     the shipped method's whole score (a perfect forecast scores 0, so its lead equals this)
  solo        the reality check over one rival alone, for every rival that scored lower (what `run.py --only ID` reports)
  stud        the studentized version: each term divided by sd_k = the standard deviation of sqrt(n_k) I*_kb over the draws
Also: whether a rule-C rival's dates start after 2019-01-06 (its "same sign from 2019" check then compares it with itself),
and that the planted ORACLE was scored with COPY only.
  weekday     for each such rule-C rival that scored lower: rival score - shipped score when the weekly tests start on each of
              the other six weekdays (same first week, 2022-01-02 on). Usage: python3 gate_audit.py
"""
import sys, os, glob, json, math, hashlib, datetime as dt
sys.dont_write_bytecode = True                         # never write __pycache__ into zoo/
HERE = os.path.dirname(os.path.abspath(__file__))
ZOO = next(p for p in (os.path.join(HERE, "zoo"), os.path.join(HERE, "..", "zoo")) if os.path.exists(os.path.join(p, "results.json")))
sys.path.insert(0, ZOO)
import common as C        # noqa: E402
import numpy as np        # noqa: E402
import run as R           # noqa: E402

DECIDED = (1, 7, 30, 90, 180, 365)
OUT = os.path.join(HERE, "gate_audit.json")


def weekday_grids(D, mid, h, orig):
    """rival score - shipped score on the weekly grids shifted by 1 to 6 days, from the first Sunday the rival has data for"""
    M = C.from_module(C.load_model(mid)); i0 = D.idx(dt.date(2022, 1, 2)); out = []
    for k in range(1, 7):
        o = [t + k for t in orig if t >= i0 and t + k + h <= D.last]
        a, _, _ = R.losses(D, M, h, o); b, _, _ = R.losses(D, R.shipped_as_model(h), h, o); m = np.isfinite(a) & np.isfinite(b)
        out.append(float(C.agg(a[m], h) - C.agg(b[m], h)))
    return out


def main():
    path = os.path.join(ZOO, "results.json"); res = json.load(open(path)); D = C.ZD(); out = {}
    assert res["meta"]["coinmetrics_file_sha"] == C.sha_file(C.CM_FILE), "zoo/results.json was made on another data file"
    for h in DECIDED:
        w = C.primary(h); orig = R.origins_for(D, w, h); IX = R.draws(D, w, h)
        Ls, _, _ = R.losses(D, R.shipped_as_model(h), h, orig)
        rows = {r["id"]: r for r in res["lengths"][str(h)]["rows"]}
        cands = {}
        for mid in sorted(i for i, r in rows.items() if r.get("counted")):
            f = glob.glob(os.path.join(ZOO, "cache", f"fc-{mid}-*.json"))
            if len(f) != 1: sys.exit(f"ABORT: need exactly one zoo/cache/fc-{mid}-*.json (found {len(f)}): run zoo/run.py first")
            b = json.load(open(f[0]))[str(h)]; assert b["n_orig"] == len(orig), (mid, h)
            Lr = np.array([np.nan if x is None else x for x in b["L"]], float)
            meta = C.from_module(C.load_model(mid)).meta
            mask = np.isfinite(Lr) & np.isfinite(Ls) & R.entry_mask(D, meta, orig, h)
            n = int(mask.sum()); diff = C.agg(Lr[mask], h) - C.agg(Ls[mask], h)
            if n != rows[mid]["n"] or abs(diff - rows[mid]["diff"]) > 1e-12: sys.exit(f"ABORT: {mid} at {h} d does not reproduce results.json")
            cands[mid] = (n, -diff, -C.boot_diffs(Lr, Ls, mask, IX, h), meta.get("rule"), rows[mid]["start"])
        p_full = C.reality_check([c[:3] for c in cands.values()], IX, h)
        if p_full != res["lengths"][str(h)]["reality_check_p"]: sys.exit(f"ABORT: reality check at {h} d gives {p_full}, results.json {res['lengths'][str(h)]['reality_check_p']}")
        Vs = np.full(len(IX), -np.inf); Vt = -np.inf; Vts = np.full(len(IX), -np.inf)
        for mid, (n, I, bI, _, _) in cands.items():
            dev = math.sqrt(n) * (np.nan_to_num(bI, nan=-np.inf) - I); sd = float(np.nanstd(math.sqrt(n) * bI))
            Vs = np.maximum(Vs, dev); Vt = max(Vt, math.sqrt(n) * I / sd); Vts = np.maximum(Vts, dev / sd)
        nfull = int(np.isfinite(Ls).sum())
        out[str(h)] = {"counted": sorted(cands), "n": nfull, "p_full": p_full, "lead_needed": float(np.quantile(Vs, 0.95, method="higher")) / math.sqrt(nfull),
                       "shipped": float(C.agg(Ls[np.isfinite(Ls)], h)), "stud": float(np.mean(Vts >= Vt)),
                       "solo": {m: C.reality_check([c[:3]], IX, h) for m, c in cands.items() if c[1] > 0},
                       "c_self_2019": sorted(m for m, c in cands.items() if c[3] == "C" and c[4] >= "2019-01-06"),
                       "weekday": {m: weekday_grids(D, m, h, orig) for m, c in cands.items() if c[3] == "C" and c[1] > 0}}
    planted = sorted({r["id"] for b in res["planted"].values() for r in b["rows"]})
    blob = {"results_sha": hashlib.sha256(open(path, "rb").read()).hexdigest(), "harness_sha": res["meta"]["harness_sha"],
            "data_sha": res["meta"]["coinmetrics_file_sha"], "planted_ids": planted, "lengths": out}
    json.dump(blob, open(OUT + ".tmp", "w"), indent=1, sort_keys=True); os.replace(OUT + ".tmp", OUT)
    for h, v in out.items():
        print(f"VERIFIED: {h} d reality check p {v['p_full']} = results.json · lead needed {v['lead_needed']:.4f} vs shipped score {v['shipped']:.4f} · "
              f"studentized p {v['stud']} · solo {v['solo']} · C rivals with no data before 2019: {v['c_self_2019'] or 'none'}"
              f" · other weekdays {({m: [round(x, 4) for x in w] for m, w in v['weekday'].items()})}")
    print(f"VERIFIED: planted rows scored together: {planted}; wrote {OUT}")


if __name__ == "__main__":
    main()
