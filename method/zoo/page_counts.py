#!/usr/bin/env python3
"""zoo/page_counts.py — the page summaries of a scoring run (PROTOCOL § 7.3 counts, § 3 secondary windows), added to the
results.json and RESULTS.md that `run.py` just wrote. Run it after a scoring run: `python3 run.py && python3 page_counts.py`.

It changes no rule and scores nothing new. Everything comes from run.py's own output and run.py's own functions:
  - eligibility for the counts = run.counted_reason (the § 7.3 exclusions: ours at that length, A-fixed, family B, R,
    unverified reimplementations), applied with the decidable gate set aside so lengths that are shown but never decided
    (§ 7.2) still get their bins counted; at decidable lengths the result must equal run.py's own counts (checked, aborts if not);
  - W19 and W22 = the same per-origin losses (zoo/cache/, the run's forecast cache) restricted to origins from 2019-01-06
    and 2022-01-02; the primary-window score is recomputed the same way and must equal run.py's (checked, aborts if not).
This file is not part of the harness sha (PROTOCOL § 8 hashes run.py, common.py, core.py and PROTOCOL.md)."""
import os, sys, json, math
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import common as C   # noqa: E402
import run as R      # noqa: E402

MARK = "\n## Page counts (PROTOCOL § 7.3; written by page_counts.py)\n"
BINS = ("clearly worse", "tied", "lower")


def eligible(meta, h, row, check):
    """None = counts on the page at this length (§ 7.3); else the shown-only reason. run.py's rule, decidable gate set aside."""
    return R.counted_reason(meta, h, dict(row, decidable=True), check)


def secondary(D, h, w, rows, metas, shas, hs, ds):
    orig = R.origins_for(D, w, h)
    Ls, _, _ = R.losses(D, R.shipped_as_model(h), h, orig)
    days = np.array([D.days[t] for t in orig])
    out = {}; worst = 0.0
    for r in rows:
        mid = r["id"]
        if mid not in metas or r.get("score") is None: continue
        p = R.fc_cache_path(mid, shas[mid], hs, ds)
        b = json.load(open(p)).get(str(h)) if os.path.exists(p) else None
        if not b or b["n_orig"] != len(orig): raise SystemExit(f"ABORT: no cached losses for {mid} at {h} d; run run.py first")
        L = np.array([np.nan if x is None else x for x in b["L"]], float)
        base = np.isfinite(L) & np.isfinite(Ls) & R.entry_mask(D, metas[mid], orig, h)
        if base.sum():
            worst = max(worst, abs((C.agg(L[base], h) - C.agg(Ls[base], h)) - r["diff"]))
        res = {}
        for ww in ("W19", "W22"):
            m = base & (days >= C.WSTART[ww]); n = int(m.sum())
            if n == 0: res[ww] = dict(n=0); continue
            d = C.agg(L[m], h) - C.agg(Ls[m], h)
            res[ww] = dict(n=n, eff_blocks=round(n / C.block(h), 2), score=C.agg(L[m], h), shipped_score=C.agg(Ls[m], h), diff=d,
                           same_sign_as_primary=bool(np.sign(d) == np.sign(r["diff"])),
                           scoreable=bool(n >= C.MIN_N and n / C.block(h) >= C.MIN_EB))
        out[mid] = res
    return out, worst


def main():
    rj = os.path.join(HERE, "results.json"); md = os.path.join(HERE, "RESULTS.md")
    out = json.load(open(rj))
    if out["meta"]["phase"] != "scoring": raise SystemExit("ABORT: results.json is not a scoring run")
    hs = C.harness_sha(); ds = C.data_sha()
    if out["meta"]["harness_sha"] != hs or out["meta"]["data_sha"] != ds: raise SystemExit("ABORT: results.json is from another harness or data sha")
    ids = [e["id"] for e in out["entries"]]
    mods = {m: C.load_model(m) for m in ids}
    metas = {m: C.from_module(mods[m]).meta for m in ids}
    shas = {m: C.sha_file(mods[m].PATH) for m in ids}
    if any(shas[e["id"]] != e["model_sha"] for e in out["entries"]): raise SystemExit("ABORT: a model file changed since the run")
    checks = out.get("checks", {}); ut = out.get("untestable") or {}
    n_ut = len(ut.get("untestable", [])); n_listed = len(ids) + n_ut
    D = C.ZD()
    page = dict(about="PROTOCOL § 7.3 counts and § 3 secondary windows, from run.py's output (page_counts.py)", lengths={})
    worst_sec = 0.0
    for hk, b in out["lengths"].items():
        h = int(hk)
        rows = [r for r in b["rows"] if r["id"] in metas]
        scored = [r for r in rows if r.get("score") is not None]
        elig, shown, ours = [], [], []
        for r in scored:
            why = eligible(metas[r["id"]], h, r, checks.get(r["id"]))
            if r.get("ours"): ours.append(dict(id=r["id"], kin=r["kin"], bin=r["bin"], diff=r["diff"], ci90=r["ci90"]))
            elif why is None: elig.append(r)
            else: shown.append(dict(id=r["id"], family=r.get("family"), rule=r.get("rule"), bin=r["bin"], reason=why))
            if r.get("decidable") and (why is None) != bool(r.get("counted")):
                raise SystemExit(f"ABORT: {r['id']} at {h} d: page eligibility disagrees with run.py's counted flag")
        counts = {k: dict(models=sorted(r["id"] for r in elig if r["bin"] == k), kin=sorted({r["kin"] for r in elig if r["bin"] == k})) for k in BINS}
        if h <= C.DECIDABLE_MAX and all(r.get("decidable") for r in elig) and counts != b["counts"]:
            raise SystemExit(f"ABORT: {h} d counts differ from run.py's")
        lower = [dict(id=r["id"], kin=r["kin"], score=r["score"], shipped_score=r["shipped_score"], diff=r["diff"], ci90=r["ci90"],
                      n=r["n"], start=r["start"], decidable=r["decidable"]) for r in elig if r["bin"] == "lower"]
        sec, wd = secondary(D, h, b["window"], scored, metas, shas, hs, ds); worst_sec = max(worst_sec, wd)
        status = ("decidable (≥ 8 effective blocks)" if h <= C.DECIDABLE_MAX else "shown, never decided (§ 7.2: too few independent outcomes)")
        page["lengths"][hk] = dict(
            shipped=b["shipped"], window=b["window"], n_origins=b["n_origins"], shipped_score=b["shipped_score"],
            shipped_eff_blocks=round(b["n_origins"] / C.block(h), 2), status=status,
            reality_check_p=b["reality_check_p"] if h <= C.DECIDABLE_MAX else None,
            counts={k: dict(n_models=len(v["models"]), n_kin=len(v["kin"]), **v) for k, v in counts.items()},
            count_eligible=len(elig), count_eligible_kin=len({r["kin"] for r in elig}),
            parts_of_ours=ours, lower_case_box=lower, shown_only=shown,
            listed=dict(listed=n_listed, scored=len(scored), untestable=n_ut,
                        line=f"of {n_listed} listed: {len(scored)} scored, {n_ut} untestable (reasons: zoo/untestable.json)"),
            secondary_windows=sec)
    page["secondary_control"] = dict(primary_diff_recomputed_max_abs_gap=worst_sec)
    if worst_sec > 1e-12: raise SystemExit(f"ABORT: primary diff recomputed from the cache differs from run.py's by {worst_sec}")
    one = page["lengths"].get("365")
    if one:
        c = one["counts"]
        def names(k): return ", ".join(c[k]["models"]) or "none"
        page["headline_1y"] = (f"1 year: {one['count_eligible']} tested models ({one['count_eligible_kin']} distinct ideas) count here. "
                               f"{c['clearly worse']['n_models']} ({c['clearly worse']['n_kin']} ideas) scored clearly worse than ours, "
                               f"{c['tied']['n_models']} tied ({names('tied')}), {c['lower']['n_models']} scored lower ({names('lower')}). "
                               f"Parts of ours, shown separately: " + (", ".join(f"{o['id']} ({o['bin']})" for o in one["parts_of_ours"]) or "none") +
                               f". {one['listed']['line'][0].upper() + one['listed']['line'][1:]}.")
    out["page"] = page
    json.dump(out, open(rj + ".tmp", "w"), indent=1, sort_keys=True, default=lambda o: o.item() if hasattr(o, "item") else str(o)); os.replace(rj + ".tmp", rj)
    f = lambda v, p=4: "-" if v is None else f"{v:.{p}f}"
    txt = open(md, encoding="utf-8").read()
    if MARK in txt: txt = txt[:txt.index(MARK)]
    L = [MARK]
    if page.get("headline_1y"): L.append(f"Headline: {page['headline_1y']}\n")
    L.append("| h | shipped | score | eff blocks | status | reality-check p | count-eligible (kin) | clearly worse: models (kin) | tied | lower (named) | parts of ours | listed |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for hk, p in page["lengths"].items():
        c = p["counts"]
        L.append(f"| {hk} | {p['shipped']} | {f(p['shipped_score'])} | {p['shipped_eff_blocks']} | {p['status']} | {f(p['reality_check_p'], 3)} | "
                 f"{p['count_eligible']} ({p['count_eligible_kin']}) | {c['clearly worse']['n_models']} ({c['clearly worse']['n_kin']}) | "
                 f"{', '.join(c['tied']['models']) or '-'} | {', '.join(c['lower']['models']) or '-'} | "
                 f"{', '.join(o['id'] + ' (' + o['bin'] + ')' for o in p['parts_of_ours']) or '-'} | {p['listed']['line']} |")
    L.append("\n### Lower than shipped (named in the case box)\n")
    L.append("| h | id | kin | score | shipped | diff | 90% CI | n | start | decidable |\n|---|---|---|---|---|---|---|---|---|---|")
    for hk, p in page["lengths"].items():
        for r in p["lower_case_box"]:
            L.append(f"| {hk} | {r['id']} | {r['kin']} | {f(r['score'])} | {f(r['shipped_score'])} | {f(r['diff'])} | [{r['ci90'][0]:.4f}, {r['ci90'][1]:.4f}] | {r['n']} | {r['start']} | {r['decidable']} |")
    L.append("\n### Shown only (never counted)\n")
    L.append("| h | id | rule | bin | shown only because |\n|---|---|---|---|---|")
    for hk, p in page["lengths"].items():
        for r in p["shown_only"]: L.append(f"| {hk} | {r['id']} | {r['rule']} | {r['bin']} | {r['reason']} |")
    L.append("\n## Secondary windows W19 and W22 (PROTOCOL § 3; rival minus shipped on the same origins; written by page_counts.py)\n")
    L.append("| h | id | primary diff | W19 n | W19 diff | W19 same sign | W22 n | W22 diff | W22 same sign |\n|---|---|---|---|---|---|---|---|---|")
    for hk, p in page["lengths"].items():
        prim = {r["id"]: r.get("diff") for r in out["lengths"][hk]["rows"] if r.get("score") is not None}
        for mid, s in p["secondary_windows"].items():
            a, z = s.get("W19", {}), s.get("W22", {})
            L.append(f"| {hk} | {mid} | {f(prim.get(mid))} | {a.get('n', 0)} | {f(a.get('diff'))} | {a.get('same_sign_as_primary', '-')} | "
                     f"{z.get('n', 0)} | {f(z.get('diff'))} | {z.get('same_sign_as_primary', '-')} |")
    open(md, "w", encoding="utf-8").write(txt.rstrip("\n") + "\n" + "\n".join(L) + "\n")
    print(f"page_counts: {len(page['lengths'])} lengths · primary diff recomputed from cache, max gap {worst_sec:.3g}")
    if page.get("headline_1y"): print("  " + page["headline_1y"])
    for hk, p in page["lengths"].items():
        c = p["counts"]
        print(f"  {hk}d eligible {p['count_eligible']} (kin {p['count_eligible_kin']}) · worse {c['clearly worse']['n_models']} · tied {c['tied']['n_models']} · "
              f"lower {c['lower']['n_models']} {c['lower']['models'] or ''} · ours {len(p['parts_of_ours'])} · shown-only {len(p['shown_only'])} · {p['listed']['line']}")


if __name__ == "__main__":
    main()
