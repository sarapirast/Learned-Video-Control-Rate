"""Re-evaluate the stored R3 models (k=5, 180k primary, seeds 3-5) with scene flags computed from visible frames only.

Fourth review S05: R3's env (Aayush's repo-pavneet rclib/env.py) reads info["an"] cut / flash / fade / scene computed
over the whole GOP, so at a window edge a flash or fade flag can depend on up to 4 frames beyond t+k. Here every
observation is built with the flags of frames 0..e, e = t + min(k, 29 - t), from tools/causal_scene_flags.py: only the
flags that truncation changes are replaced (where the truncated and full-GOP rebuilds differ), so every other input is
the stored one. Same models, settings and real encodes as exp_next/final/eval_r3.py (test) and exp_next/test2/eval_t2.py
(test2). Nothing is trained; Aayush's code and data are only read.

  --parity N   first N GOPs with the full-GOP flags through the same patched path: must equal the stored rows exactly
  (default)    causal flags on the whole split

Env (set by tools/r3_causal_flags.sbatch): RC_ARM=res RC_RES_RANGE=6 RC_RES_RECAP=bit RC_METRIC=dpsnr RC_CODEC=<enc>
  RC_CTRL_SETTING=1.0:6:1.0:2:3:4:1:1:1:0:3 RC_WORK=/scratch1/pbanga/rcwork_flags/<enc>_<split> (symlinks to Aayush's)
Out: results/v1/r3_causal_flags/r3_<split>_<enc>[_parity].pkl = {seed: rows}; never overwritten.
"""
import argparse
import json
import os
import pickle
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/scratch1/aayushso/ee599/repo-pavneet")
sys.path.insert(0, HERE)
from rclib import config as C, env as E, policies as P, runner  # noqa: E402
import causal_scene_flags as CF  # noqa: E402

A = "/scratch1/aayushso/ee599"
SM = f"{A}/results_v1/next/exp5/shifts_smooth.json"
F4 = "1.0:6:1.0:2:3:4:1:1:1:0:3"
RUN = "res_k5_fixed_no-level_f4_lam0.17_st360k_r6_capbit_meanpooled_bcinit_wu20k_s{s}"
OUT = "/scratch1/pbanga/ee599/results/v1/r3_causal_flags"
KEYS = ("cut", "flash", "fade")


def stored_rows(split, s):
    if split == "test":
        return pickle.load(open(f"{A}/results_v1/final/r3_test_{C.CODEC}.pkl", "rb"))[(s, "180k")]
    return pickle.load(open(f"{A}/results_v1/test2/r3k5_test2_{C.CODEC}.pkl", "rb"))[(s, 5)]


_FL = {}


def visible_flags(info, gid, e, full):
    """Flags as seen with frames 0..e (full=True: the stored full-GOP flags, for the parity check)."""
    key = (gid, e, full)
    if key not in _FL:
        an = info["an"]
        st = {k: np.asarray(an[k]).astype(np.int8) for k in KEYS}
        if full:
            out = st
        else:
            last = len(an["cut"]) - 1
            fe, ff = CF.flags(an, e), CF.flags(an, last)
            out = {k: np.where(fe[k] != ff[k], fe[k], st[k]).astype(np.int8) for k in KEYS}
        out["scene"] = np.cumsum(out["cut"]).astype(np.int16) if not full else np.asarray(an["scene"])
        _FL[key] = out
    return _FL[key]


def patch(env, full):
    orig = env._obs

    def _obs():
        t = env.t
        e = t + min(env.k_ep, len(env.info["an"]["cut"]) - 1 - t)
        f = visible_flags(env.info, env.gid, e, full)
        info, T, cut = env.info, env.T, env.cut
        env.info = {**info, "an": {**info["an"], **f}}
        T2 = np.array(T, copy=True)
        T2[:, 5], T2[:, 6], T2[:, 7] = f["cut"], f["flash"], f["fade"]
        env.T, env.cut = T2, f["cut"]
        try:
            return orig()
        finally:
            env.info, env.T, env.cut = info, T, cut
    env._obs = _obs


def episode(item):
    spec, ipath, gid, b, envkw, full = item
    infos = P._infos(ipath)
    key = repr(sorted((k, v) for k, v in spec.items() if k != "curve"))
    if key not in P._cache:
        P._cache[key] = P.make(spec)
    pol = P._cache[key]
    env = E.make_env({gid: infos[gid]}, **envkw)
    patch(env, full)
    env.force(gid, b)
    obs, _ = env.reset()
    done = False
    while not done:
        obs, r, done, _, res = env.step(pol(env, obs))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", choices=("test", "test2"), required=True)
    ap.add_argument("--parity", type=int, default=0)
    ap.add_argument("--seeds", default="3,4,5")
    a = ap.parse_args()
    assert C.RES and max(C.ACTIONS) == 6 and C.RES_RECAP == "bit"
    assert os.environ.get("RC_CTRL_SETTING") == F4 and os.environ.get("RC_METRIC") == "dpsnr"
    assert C.WORK.startswith("/scratch1/pbanga/"), C.WORK
    ipath = os.path.join(C.WORK, "results_infos", "infos_slim.pkl")
    infos = pickle.load(open(ipath, "rb"))
    ids = sorted(g for g, x in infos.items() if x["gop"]["split"] == a.split)
    assert ids, a.split
    if a.parity:
        ids = ids[:a.parity]
    mean = json.load(open(SM))[f"{C.CODEC}|5|pooled"]
    os.makedirs(OUT, exist_ok=True)
    dest = f"{OUT}/r3_{a.split}_{C.CODEC}{'_parity' if a.parity else ''}.pkl"
    assert not os.path.exists(dest), f"{dest} exists; never overwrite"
    res, ok, tot = {}, 0, 0
    for s in [int(x) for x in a.seeds.split(",")]:
        d = os.path.join(C.results_dir("rl"), RUN.format(s=s))
        ra = pickle.load(open(f"{d}/eval.pkl", "rb"))["args"]
        assert ra["k"] == 5 and ra["drop"] == "level" and ra["res_mean"] == "pooled" and ra["extra"] == "f4", ra
        envkw = {"k": 5, "mode": "fixed", "drop": ("level",), "prior": False, "extra": "f4", "res_mean": mean,
                 "k_sampler": None}
        spec = {"kind": "sb3", "path": f"{d}/model_180993.zip", "algo": "ppo"}
        items = [(spec, ipath, g, b, envkw, bool(a.parity)) for g in ids for b in C.BUDGET_QPS]
        rows = runner.pmap(episode, items, desc=f"{a.split} s{s} {'parity' if a.parity else 'causal flags'}")
        res[s] = rows
        st = {(r["gid"], r["budget"]): r for r in stored_rows(a.split, s)}
        same = [abs(r["score"] - st[(r["gid"], r["budget"])]["score"]) < 1e-9
                and list(r["qps"]) == list(st[(r["gid"], r["budget"])]["qps"]) for r in rows]
        ok, tot = ok + sum(same), tot + len(same)
        print(f"seed {s}: rows equal to the stored rows {sum(same)}/{len(same)}; "
              f"mean score {np.mean([r['score'] for r in rows]):+.4f} vs stored "
              f"{np.mean([st[(r['gid'], r['budget'])]['score'] for r in rows]):+.4f}", flush=True)
    pickle.dump(res, open(dest, "wb"))
    print(f"{'PARITY' if a.parity else 'CAUSAL'} {a.split} {C.CODEC}: equal to stored {ok}/{tot} -> {dest}")
    if a.parity and ok != tot:
        sys.exit(3)


if __name__ == "__main__":
    main()
