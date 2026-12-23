"""pass3_sensitivity.py: three variants of the batch-4 models, fixed before any score in PREREG-2026-12-23-PASS3.md, section 4.
S1  NVT_SIGNAL with its transaction volume 1 day late instead of 15
S2  TSMOM with a 7-day look-back instead of 365
S3  GARCH_11_T with the range rule every other point model uses, instead of its own range (1 to 90 days only)
None of them is a registered entry, and none is ever counted, whatever it shows. Same dates, score and draws as run.py. At 30 and 90 days each
one is compared with the first method (RW_VOL) and with the page's present one (RW_TERM, near_update.py).
Usage: python3 pass3_sensitivity.py              after run.py; writes pass3_sensitivity.json
       python3 pass3_sensitivity.py --controls   the look-ahead check only, no score"""
import sys, os, json, datetime as dt
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import common as C        # noqa: E402
import numpy as np        # noqa: E402
import run as R           # noqa: E402

NEXT_DAY = "TxVolUSD_next_day"


def nvt_next_day(D):
    N = C.load_model("NVT_SIGNAL"); D._extra.setdefault(NEXT_DAY, dict(D._extra[N.SERIES], avail_lag_days=1)); days, v = C.full_daily(D, NEXT_DAY)
    with np.errstate(divide="ignore", invalid="ignore"): return np.log10(D.series("CapMrktCurUSD") / C.on_days(D, days, C.sma(v, N.WINDOW)))


def variants():
    T, G = C.load_model("TSMOM"), C.load_model("GARCH_11_T")
    return {"S1": (C.HZ[:6], C.Model("NVT_SIGNAL_1D", dict(id="NVT_SIGNAL_1D", family="B", rule="B-signal", kin="NVT"), C.b_signal("NVT_SIGNAL_1D", nvt_next_day))),
            "S2": (C.HZ, C.Model("TSMOM_7D", dict(id="TSMOM_7D", family="A", rule="A-wf", kin="MOMENTUM"), lambda D, t, h: T.fn(D, t, h, look=7))),
            "S3": (C.NEAR, C.Model("GARCH_11_T_COMMON_RANGE", dict(id="GARCH_11_T_COMMON_RANGE", family="A", rule="A-wf", kin="GARCH"), G.fn, grid="weekly"))}


def main():
    D = C.ZD(); hs, ds = C.harness_sha(), C.data_sha(); sha = C.sha_file(C.load_model("GARCH_11_T").PATH); R.load_fits([R.fit_cache_path("GARCH_11_T", sha, hs, ds)]); V = variants()
    la = R.ctrl_lookahead(D, {k: M for k, (_, M) in V.items()}, C.LA_DATES, "honest"); assert la["worst"] == 0, la
    print(f"VERIFIED: look-ahead on cut data -> max |diff| {la['worst']:.1g} over {la['comparisons']} comparisons, {sum(la['defined'].values())} with both forecasts defined", flush=True)
    if "--controls" in sys.argv: return
    res = json.load(open(R.OUT_JSON)); assert (res["meta"]["harness_sha"], res["meta"]["data_sha"], res["meta"]["phase"]) == (hs, ds, "scoring"), "run.py first"
    sys.path.insert(0, next(p for p in (os.path.join(HERE, ".."), os.path.join(HERE, "..", "live-tool")) if os.path.exists(os.path.join(p, "near_update.py"))))
    import near_update as U; out = {}
    for k, (hz, M) in V.items():
        out[k] = dict(id=M.id, lengths={})
        for h in hz:
            w = C.primary(h); o = R.origins_for(D, w, h); mine = R.losses(D, M, h, o); ref = {C.SHIPPED[h]: R.losses(D, R.shipped_as_model(h), h, o)[0]}
            if h in U.ADOPT: ref[U.ID] = U.score(D, o, h, U.setup(D, h, "term"), U.CYCLE)[0]
            out[k]["lengths"][str(h)] = {a: R.row_for(D, M, h, w, o, L, cached=mine)[0] for a, L in ref.items()}
            for a, r in out[k]["lengths"][str(h)].items():
                print(f"  {k} {M.id:<24} {h:>4} d vs {a:<8} " + ("no test date" if not r["n"] else f"{r['score']:.5f} vs {r['shipped_score']:.5f}  {r['diff']:+.5f} [{r['ci90'][0]:+.5f}, {r['ci90'][1]:+.5f}] n {r['n']} · {r['bin']} · {r['status']}"), flush=True)
    json.dump(dict(prereg="PREREG-2026-12-23-PASS3.md", made_utc=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), harness_sha=hs, data_sha=ds, lookahead_max_diff=la["worst"], variants=out),
              open(os.path.join(HERE, "pass3_sensitivity.json"), "w"), indent=1)


if __name__ == "__main__": main()
