"""Sealed extension run: DP-means best-of-10 random orders (lowest objective) versus one random order.

Usage: run_extension.py <out_dir>. Refuses to start if the seal is broken or <out_dir>/extension.json exists.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, ".."))
sys.path[:0] = [os.path.join(PKG, "src"), os.path.join(PKG, "..", "..", "toolkit")]

import numpy as np
from prt import integrity
import dpmeans as dm

EVAL_SEEDS = range(100, 120)
RESTARTS = 10


def preflight(out_dir, pkg=PKG):
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        raise SystemExit("no seal: results/freeze.json missing")
    broken = integrity.check_seal(pkg)
    if broken:
        raise SystemExit(f"seal broken: {broken}")
    if os.path.exists(os.path.join(out_dir, "extension.json")):
        raise SystemExit("refusing to overwrite existing results")


def main(out_dir):
    preflight(out_dir)
    progress = os.path.join(out_dir, "progress.jsonl")
    units = []
    for name in dm.DATASETS:
        X, y = dm.load(name)
        k = len(np.unique(y))
        for s in EVAL_SEEDS:
            Xc, yc = dm.split(X, y, s, scale=False)
            lam = dm.farthest_first_lambda(Xc, k)
            r = dm.run_dp_best_of(Xc, yc, lam, s, RESTARTS)
            km1 = dm.run_kmeans(Xc, yc, k, s, n_init=1)
            km10 = dm.run_kmeans(Xc, yc, k, s, n_init=RESTARTS)
            unit = {"dataset": name, "seed": s, "lambda": lam, "best": r, "km1_nmi": km1["nmi"], "km10_nmi": km10["nmi"]}
            integrity.append_progress(progress, unit)
            units.append(unit)
    with integrity.open_new(os.path.join(out_dir, "extension.json")) as f:
        json.dump({"eval_seeds": list(EVAL_SEEDS), "restarts": RESTARTS, "units": units}, f, indent=1)
    print(f"wrote {len(units)} units")


if __name__ == "__main__":
    main(sys.argv[1])
