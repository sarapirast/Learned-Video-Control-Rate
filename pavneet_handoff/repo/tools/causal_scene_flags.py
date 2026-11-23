"""Scene flags of frames 0..e computed from frames 0..e only (fourth review, S05).

R3's environment (repo-pavneet rclib/env.py) reads info["an"] cut / flash / fade / scene, which rclib.features.detect_cuts
computed over the whole GOP: flash rejection looks at t+1 and t+2, and the fade rule back-fills a run once it reaches
4 frames. This module rebuilds the flags from the stored per-frame detector votes (v_hist, v_msad, v_fp: causal, they
use frames <= t) with the same flash and fade rules applied to frames 0..e only. With e = 29 it must reproduce the
stored flags exactly (checked by `python tools/causal_scene_flags.py <infos_slim.pkl>`).
"""
import sys

import numpy as np

FLASH_BACK = 0.12   # rclib.features.DETECT["flash_back"]; verified below against the stored flags


def flags(an, e, flash_back=FLASH_BACK):
    n = e + 1
    vh, vm, vf = (np.asarray(an[k][:n], np.int8) for k in ("v_hist", "v_msad", "v_fp"))
    cut = ((vh == 1) & ((vm == 1) | (vf == 1))).astype(np.int8)
    cut[0] = 0
    flash = np.zeros(n, np.int8)
    h = np.asarray(an["hist"], float)
    for t in np.flatnonzero(cut):
        if not cut[t]:          # removed by an earlier flash (same loop order as detect_cuts)
            pass
        for back in (1, 2):
            if t + back < n and t >= 1:
                d = 0.5 * (((h[t + back] - h[t - 1]) ** 2) / (h[t + back] + h[t - 1] + 1e-9)).sum()
                if d < flash_back:
                    flash[t:t + back] = 1
                    cut[t] = 0
                    if t + back < n:
                        cut[t + back] = 0
                    break
    m = np.asarray(an["mean"][:n], float)
    fade = np.zeros(n, np.int8)
    dm = np.diff(m, prepend=m[0])
    run = 0
    for t in range(1, n):
        run = run + 1 if (abs(dm[t]) > 1.5 and np.sign(dm[t]) == np.sign(dm[t - 1])) else 0
        if run >= 4:
            fade[t - run:t + 1] = 1
    T = len(an["cut"])
    out = {}
    for k, v in (("cut", cut), ("flash", flash), ("fade", fade)):
        out[k] = np.zeros(T, np.int8)
        out[k][:n] = v
    out["scene"] = np.cumsum(out["cut"]).astype(np.int16)
    return out


def check(infos):
    bad = {}
    for g, x in infos.items():
        an = x["an"]
        f = flags(an, len(an["cut"]) - 1)
        for k in ("cut", "flash", "fade", "scene"):
            if not np.array_equal(f[k], np.asarray(an[k]).astype(f[k].dtype)):
                bad.setdefault(k, []).append(g)
    return bad


if __name__ == "__main__":
    import pickle
    for p in sys.argv[1:]:
        I = pickle.load(open(p, "rb"))
        b = check(I)
        print(p, len(I), "GOPs; mismatches:", {k: len(v) for k, v in b.items()} or "none",
              {k: v[:3] for k, v in b.items()})
