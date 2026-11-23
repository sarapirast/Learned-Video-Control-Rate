"""Report for tools/r3_causal_flags_eval.py (fourth review S05). No encodes; reads saved rows.

test: R3 rows rescored with Aayush's report scorer (exp_next/final/report.py, Scorer(cap=True), the Table I / II
convention), hole episodes excluded, seeds averaged per case, 95 % clip bootstrap (2,000): R3 causal - R3 stored and
R3 causal - controller (the primary). test2: the rows' own scores (same metric for both runs), R3 causal - R3 stored.

  /scratch1/aayushso/envs/ee599/bin/python -I tools/r3_causal_flags_report.py > results/v1/r3_causal_flags/report.md
"""
import os
import pickle
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "/scratch1/aayushso/ee599/exp_next/final")
import report as R  # noqa: E402

D = "/scratch1/pbanga/ee599/results/v1/r3_causal_flags"
A = "/scratch1/aayushso/ee599/results_v1"


def main():
    L = ["# R3 with scene flags from visible frames only (fourth review S05)", "",
         "Same models (k=5, 180k, seeds 3-5), settings and real encodes as the stored test / test2 passes; only the scene "
         "flags that truncation to frames 0..t+k changes are replaced. Parity (3 test GOPs, full-GOP flags through the "
         "patched path) equalled the stored rows 36/36 on both encoders.", ""]
    for enc in ("x264", "x265"):
        L += [f"## {enc}", ""]
        S = R.Scorer(enc, cap=True)
        new = pickle.load(open(f"{D}/r3_test_{enc}.pkl", "rb"))
        old = pickle.load(open(f"{A}/final/r3_test_{enc}.pkl", "rb"))
        rows = []
        for s in (3, 4, 5):
            for lab, rr in (("causal", new[s]), ("stored", old[(s, "180k")])):
                for r in rr:
                    rows.append(S.row(lab, r["gid"], r["budget"], 5, r["bits"], r["psnr"], s))
        f4 = [x for x in R.load_r3(enc, "test", S) if x["method"] == "final4"]
        d = pd.DataFrame(rows)
        d = d[~d.hole]
        P = d.pivot_table(index=["gid", "level", "clip"], columns="method", values="score").reset_index()
        c = pd.DataFrame(f4).set_index(["gid", "level"]).score
        P["ctrl"] = [c[(g, l)] for g, l in zip(P.gid, P.level)]
        same = sum(int(list(a["qps"]) == list(b["qps"])) for s in (3, 4, 5)
                   for a, b in zip(sorted(new[s], key=lambda r: (r["gid"], r["budget"])),
                                   sorted(old[(s, "180k")], key=lambda r: (r["gid"], r["budget"]))))
        L += [f"test (hole excluded, n {len(P)}, {P['clip'].nunique()} clips); identical QP plans {same} of "
              f"{3 * len(new[3])} episodes",
              f"- R3 causal - R3 stored: {R.fmt(R.boot((P.causal - P.stored).values, P['clip'].values))}",
              f"- R3 stored - controller (paper primary): {R.fmt(R.boot((P.stored - P.ctrl).values, P['clip'].values))}",
              f"- R3 causal - controller: {R.fmt(R.boot((P.causal - P.ctrl).values, P['clip'].values))}"]
        dd = d[d.method == "causal"]
        for s, g in dd.groupby("seed"):
            m = g.set_index(["gid", "level"]).score - pd.Series({(x, y): c[(x, y)] for x, y in zip(g.gid, g.level)})
            L.append(f"  - seed {s} causal - controller: {m.mean():+.3f}")
        p2 = f"{D}/r3_test2_{enc}.pkl"
        if os.path.exists(p2):
            new2 = pickle.load(open(p2, "rb"))
            old2 = pickle.load(open(f"{A}/test2/r3k5_test2_{enc}.pkl", "rb"))
            o = {(s, r["gid"], r["budget"]): r["score"] for s in (3, 4, 5) for r in old2[(s, 5)]}
            t = pd.DataFrame([{"gid": r["gid"], "level": r["budget"], "seed": s, "diff": r["score"] - o[(s, r["gid"], r["budget"])]}
                              for s in (3, 4, 5) for r in new2[s]])
            t = t.groupby(["gid", "level"])["diff"].mean().reset_index()
            t["clip"] = t.gid.str.split("@").str[0]
            L += [f"- test2 R3 causal - R3 stored (rows' own scores, all episodes, n {len(t)}, {t['clip'].nunique()} clips): "
                  f"{R.fmt(R.boot(t['diff'].values, t['clip'].values))}"]
        else:
            L.append("- test2: not finished")
        L.append("")
    print("\n".join(L))


if __name__ == "__main__":
    main()
