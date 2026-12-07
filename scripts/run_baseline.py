"""Baseline (development slice): DP-means versus k-means NMI on the 8 Table 1 sets, split seeds 0 to 9. --raw skips z-scoring."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "src"), os.path.join(HERE, "..", "..", "..", "toolkit")]

import numpy as np
from prt import integrity
import dpmeans as dm

DEV_SEEDS = range(10)


def main(out_dir, scale=True):
    out = os.path.join(out_dir, "baseline.json")
    progress = os.path.join(out_dir, "progress.jsonl")
    summary = {}
    for name in dm.DATASETS:
        X, y = dm.load(name)
        k = len(np.unique(y))
        dp, km = [], []
        for s in DEV_SEEDS:
            Xc, yc = dm.split(X, y, s, scale=scale)
            lam = dm.farthest_first_lambda(Xc, k)
            d = dm.run_dp(Xc, yc, lam, s)
            m = dm.run_kmeans(Xc, yc, k, s)
            dp.append(d)
            km.append(m)
            integrity.append_progress(progress, {"dataset": name, "seed": s, "lambda": lam, "dp": d, "kmeans": m})
        summary[name] = {"n": int(len(y)), "classes": k,
                         "dp_nmi_mean": float(np.mean([r["nmi"] for r in dp])),
                         "km_nmi_mean": float(np.mean([r["nmi"] for r in km])),
                         "dp_k_mean": float(np.mean([r["k"] for r in dp]))}
    with integrity.open_new(out) as f:
        json.dump(summary, f, indent=1)
    for name, s in summary.items():
        print(f"{name:14s} n={s['n']:5d} dp={s['dp_nmi_mean']:.3f} km={s['km_nmi_mean']:.3f} dp_k={s['dp_k_mean']:.1f}")


if __name__ == "__main__":
    main(sys.argv[1], scale="--raw" not in sys.argv)
