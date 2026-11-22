"""Saved-result analyses for the paper revision (2026-11-22). No encodes, no training; reads Aayush's stored rows
read-only through his report scorer (exp_next/final/report.py, capped curves = the Table I convention).

  /scratch1/aayushso/envs/ee599/bin/python -I tools/review_saved_analyses.py > results/v1/review_saved_analyses.md

1. Per-GOP test: controller S(k) - S(5) for k = 10, 29 (paired, 95 % clip bootstrap), hole included and excluded.
2. Bitrate equivalent of a dB gain: local slope of the constant-QP curve at the budget, dPSNR per 1 % bits
   (PSNR linear in log bits, as rclib.metrics), median over test (GOP, level); gain / slope = % bits.
3. Exclusion counts: level-24 hole episodes by split and codec.
4. R3 per seed and cluster counts on test.
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "/scratch1/aayushso/ee599/exp_next/final")
import report as R  # noqa: E402

GAINS = {"x264": {"test": 0.067, "test2": 0.044}, "x265": {"test": 0.163, "test2": 0.187}}


def slope_pct(cv, B):
    """dPSNR per +1 % bits at bits = B on the curve (PSNR linear in log bits between measured points)."""
    lb, p = np.log(np.asarray(cv["bits"], float)), np.asarray(cv["psnr"], float)
    o = np.argsort(lb)
    lb, p = lb[o], p[o]
    x = np.log(B)
    j = int(np.clip(np.searchsorted(lb, x), 1, len(lb) - 1))
    d = (p[j] - p[j - 1]) / (lb[j] - lb[j - 1])
    return d * np.log(1.01)


def main():
    L = ["# Saved-result analyses for the paper revision (no encodes, no training)", "",
         "Source: Aayush's stored rows via exp_next/final/report.py Scorer(cap=True) (capped curves, Table I convention). "
         "CIs: 95 % percentile bootstrap over clips, 2,000 resamples (shift_report.boot). * = CI excludes 0.", ""]
    for enc in ("x264", "x265"):
        S = R.Scorer(enc, cap=True)
        d = pd.DataFrame(R.load_final4_k(enc, "test", S))
        L += [f"## {enc}", "", f"Controller rows on test: {len(d)} ({d.gid.nunique()} GOPs, {d['clip'].nunique()} clips); "
              f"hole episodes {int(d[d.k == 5].hole.sum())} of {int((d.k == 5).sum())} per k.", ""]
        for incl in (True, False):
            dd = d if incl else d[~d.hole]
            P = dd.pivot_table(index=["gid", "level", "clip"], columns="k", values="score").reset_index()
            means = " ".join(f"k{k} {P[k].mean():+.4f}" for k in R.KS)
            L.append(f"- hole {'included' if incl else 'excluded'} (n {len(P)}): means {means}")
            for k in (2, 10, 29):
                diff = P[k] - P[5]
                L.append(f"  - S(k{k}) - S(k5): {R.fmt(R.boot(diff.values, P['clip'].values))}")
        # slope at the budget, test (GOP, level), all levels
        sl = []
        for gid in d.gid.unique():
            x = S.inf[gid]
            for lev, B in x["budget"].items():
                sl.append(slope_pct(S.curve(gid), B))
        sl = np.asarray(sl)
        med = float(np.median(sl))
        L += ["", f"Local slope at the budget (dB per +1 % bits), test (GOP, level) n {len(sl)}: median {med:.3f}, "
              f"mean {sl.mean():.3f}, IQR {np.percentile(sl, 25):.3f} to {np.percentile(sl, 75):.3f}"]
        for split, g in GAINS[enc].items():
            L.append(f"- R3 gain {split} {g:+.3f} dB ~ {g / med:.2f} % bits at the median slope "
                     f"({g / 0.17:.2f} % at the metric's 0.17)")
        # R3 per seed, test
        r3 = pd.DataFrame(R.load_r3(enc, "test", S))
        f4 = r3[r3.method == "final4"].set_index(["gid", "level"]).score
        r = r3[(r3.method == "R3 180k") & ~r3.hole]
        f4h = r3[(r3.method == "final4") & ~r3.hole].set_index(["gid", "level"]).score
        L.append("")
        for s, g in r.groupby("seed"):
            gg = g.set_index(["gid", "level"]).score
            dd = (gg - f4h.reindex(gg.index)).dropna()
            L.append(f"- R3 seed {s} - controller, test, hole excluded: {dd.mean():+.3f} (n {len(dd)})")
        L.append(f"- test clusters (clips) in the R3 primary: {r['clip'].nunique()}")
        L.append("")
    # hole counts by split
    L += ["## Level-24 hole episodes by split (GOP x level, per k)", ""]
    for enc in ("x264", "x265"):
        S = R.Scorer(enc, cap=True)
        for split in ("train", "val", "test"):
            n = h = 0
            for gid, x in S.inf.items():
                if x["gop"]["split"] != split:
                    continue
                cv = S.curve(gid)
                for lev, B in x["budget"].items():
                    n += 1
                    h += int(B > max(cv["bits"]))
            L.append(f"- {enc} {split}: {h} of {n} (GOP, level) episodes")

    print("\n".join(L))


if __name__ == "__main__":
    main()
