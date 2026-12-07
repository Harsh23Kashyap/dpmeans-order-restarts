"""Independent validator for the sealed extension run.

Reads only the raw outputs (extension.json, progress.jsonl, analysis.json) and the rules in
PROTOCOL.md. Does not import anything from src/ or scripts/.

Usage: validate_extension.py <run_dir> <out_json>
"""
import copy
import hashlib
import json
import os
import sys

import numpy as np

SETS = {"wine", "iris", "pima", "soybean", "car", "balance", "breast_cancer", "vehicle"}
SEEDS = list(range(100, 120))
RESTARTS = 10
MAX_PASSES = 100
MARGIN = 0.01
DISCORDANT_FLOOR = 30
MECHANISM_SHARE = 0.3
N_BOOT = 10000
CI_TOL = 2e-3


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def nmi_range_ok(v):
    return isinstance(v, float) and -1e-12 <= v <= 1 + 1e-12


def recompute(units):
    by_set = {}
    for u in units:
        by_set.setdefault(u["dataset"], []).append(u["best"]["nmi"] - u["best"]["single_nmi"])
    names = sorted(by_set)
    diffs = [np.array(by_set[s]) for s in names]
    est = float(np.mean([d.mean() for d in diffs]))
    rng = np.random.default_rng(0)
    boots = np.empty(N_BOOT)
    for b in range(N_BOOT):
        boots[b] = np.mean([d[rng.integers(0, len(d), len(d))].mean() for d in diffs])
    lo, hi = np.percentile(boots, [2.5, 97.5])
    discordant = int(sum(int((np.abs(d) > 1e-12).sum()) for d in diffs))
    lower = sum(1 for u in units if u["best"]["objective"] < u["best"]["single_objective"] - 1e-9)
    if discordant < DISCORDANT_FLOOR:
        verdict = "inconclusive (discordant pairs under 30)"
    elif lo > 0 and est >= MARGIN:
        verdict = "improvement"
    elif hi < 0 and est <= -MARGIN:
        verdict = "harm"
    elif -MARGIN < lo and hi < MARGIN:
        verdict = "tie"
    else:
        verdict = "inconclusive"
    return {"estimate": est, "ci95": [float(lo), float(hi)], "discordant": discordant,
            "mechanism_objective_lower": lower, "mechanism_pass": lower >= MECHANISM_SHARE * len(units),
            "units": len(units), "verdict": verdict,
            "per_set": {s: float(d.mean()) for s, d in zip(names, diffs)}}


def check(ext, progress, analysis):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    units = ext["units"]
    add("restarts equal 10", ext.get("restarts") == RESTARTS, str(ext.get("restarts")))
    add("eval seeds are 100 to 119", ext.get("eval_seeds") == SEEDS, "")
    add("160 units", len(units) == len(SETS) * len(SEEDS), f"{len(units)} of {len(SETS) * len(SEEDS)}")
    keys = [(u["dataset"], u["seed"]) for u in units]
    expected = {(s, k) for s in SETS for k in SEEDS}
    add("membership: each set and evaluation seed exactly once, no development seed",
        len(set(keys)) == len(keys) and set(keys) == expected,
        f"{len(set(keys) & expected)} of {len(expected)} expected keys, {len(keys) - len(set(keys))} duplicates")
    order_ok = all(units[i]["seed"] == SEEDS[i % len(SEEDS)] for i in range(len(units)))
    blocks = [units[i]["dataset"] for i in range(0, len(units), len(SEEDS))]
    order_ok = order_ok and all(units[i]["dataset"] == blocks[i // len(SEEDS)] for i in range(len(units)))
    add("order: sets in contiguous blocks, seeds ascending within each", order_ok, ",".join(blocks))
    add("progress.jsonl matches extension.json unit by unit, in order", progress == units,
        f"{len(progress)} progress lines")

    bad_range, bad_obj, bad_tie, bad_k, bad_iter, bad_lam = [], [], [], [], [], []
    for u in units:
        b, tag = u["best"], f"{u['dataset']}/{u['seed']}"
        if not all(nmi_range_ok(v) for v in (b["nmi"], b["single_nmi"], u["km1_nmi"], u["km10_nmi"])):
            bad_range.append(tag)
        if b["objective"] > b["single_objective"] + 1e-9:
            bad_obj.append(tag)
        if abs(b["objective"] - b["single_objective"]) <= 1e-9 * max(1.0, abs(b["objective"])):
            if abs(b["nmi"] - b["single_nmi"]) > 1e-12 or b["k"] != b["single_k"]:
                bad_tie.append(tag)
        if not (isinstance(b["k"], int) and b["k"] >= 1 and isinstance(b["single_k"], int) and b["single_k"] >= 1):
            bad_k.append(tag)
        if not (1 <= b["iterations"] <= MAX_PASSES):
            bad_iter.append(tag)
        if not (u["lambda"] > 0):
            bad_lam.append(tag)
    add("all NMI values in [0, 1]", not bad_range, ",".join(bad_range[:5]))
    add("best-of-10 objective at or below the single-order objective (control is one of the 10)", not bad_obj,
        ",".join(bad_obj[:5]))
    add("equal objectives imply equal NMI and cluster count", not bad_tie, ",".join(bad_tie[:5]))
    add("cluster counts are positive integers", not bad_k, ",".join(bad_k[:5]))
    add("passes within 1 to 100", not bad_iter, ",".join(bad_iter[:5]))
    add("lambda positive", not bad_lam, ",".join(bad_lam[:5]))

    rec = recompute(units)
    add("primary estimate matches analysis.json exactly (1e-12)", abs(rec["estimate"] - analysis["estimate"]) <= 1e-12,
        f"recomputed {rec['estimate']:.10f}, reported {analysis['estimate']:.10f}")
    for s, v in rec["per_set"].items():
        add(f"per-set mean difference {s}", abs(v - analysis["per_set"].get(s, float("nan"))) <= 1e-12, f"{v:.10f}")
    add("per-set keys match", set(rec["per_set"]) == set(analysis["per_set"]), "")
    for f in ("discordant", "mechanism_objective_lower", "units", "mechanism_pass", "verdict"):
        add(f"{f} matches", rec[f] == analysis[f], f"recomputed {rec[f]}, reported {analysis[f]}")
    ci_ok = all(abs(a - b) <= CI_TOL for a, b in zip(rec["ci95"], analysis["ci95"]))
    add(f"95% bootstrap interval within {CI_TOL} (independent resampling stream)", ci_ok,
        f"recomputed {rec['ci95'][0]:.5f} to {rec['ci95'][1]:.5f}")
    add("discordant pairs at or above floor 30", rec["discordant"] >= DISCORDANT_FLOOR, f"{rec['discordant']} of {len(units)}")
    return checks, rec


def corruptions(ext):
    out = []
    u = ext["units"]

    def mk(name, fn):
        e = copy.deepcopy(ext)
        fn(e["units"])
        if e == ext:
            raise ValueError(f"corruption '{name}' left the data unchanged")
        out.append((name, e))

    mk("reorder: swap units 0 and 1", lambda us: us.__setitem__(slice(0, 2), [us[1], us[0]]))
    mk("score change: best NMI of unit 5 plus 0.05", lambda us: us[5]["best"].__setitem__("nmi", us[5]["best"]["nmi"] + 0.05))
    mk("membership change: unit 3 seed replaced by development seed 3", lambda us: us[3].__setitem__("seed", 3))
    mk("membership change: drop last unit", lambda us: us.pop())
    idx = next(i for i, x in enumerate(u) if x["best"]["objective"] < x["best"]["single_objective"] - 1e-9)
    mk(f"label flip: swap arms on unit {idx} where objectives differ",
       lambda us: us[idx]["best"].update({"nmi": us[idx]["best"]["single_nmi"], "single_nmi": us[idx]["best"]["nmi"],
                                          "objective": us[idx]["best"]["single_objective"],
                                          "single_objective": us[idx]["best"]["objective"]}))
    mk("label flip: dataset of unit 0 relabelled iris", lambda us: us[0].__setitem__("dataset", "iris"))
    return out


def main(run_dir, out_path):
    paths = {n: os.path.join(run_dir, n) for n in ("extension.json", "progress.jsonl", "analysis.json")}
    ext = json.load(open(paths["extension.json"]))
    progress = [json.loads(line) for line in open(paths["progress.jsonl"]) if line.strip()]
    analysis = json.load(open(paths["analysis.json"]))
    checks, rec = check(ext, progress, analysis)
    ctests = []
    for name, bad in corruptions(ext):
        try:
            c, _ = check(bad, progress, analysis)
            rejected = not all(x["ok"] for x in c)
        except (KeyError, TypeError, ValueError, StopIteration):
            rejected = True
        ctests.append({"name": name, "rejected": rejected})
    base = os.path.abspath(os.path.join(run_dir, "..", ".."))
    record = {"validator": "validate/validate_extension.py",
              "inputs": {os.path.relpath(p, base): sha256(p) for p in paths.values()},
              "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in ctests),
              "checks": checks, "corruption_tests": ctests,
              "recomputed": {"primary_endpoint": rec["estimate"], "ci95": rec["ci95"], "per_set": rec["per_set"],
                             "discordant": rec["discordant"], "mechanism_objective_lower": rec["mechanism_objective_lower"],
                             "units": rec["units"], "verdict": rec["verdict"]}}
    with open(out_path, "w") as f:
        json.dump(record, f, indent=1)
    print(f"passed={record['passed']} checks {sum(c['ok'] for c in checks)} of {len(checks)}, "
          f"corruptions rejected {sum(t['rejected'] for t in ctests)} of {len(ctests)}")
    return 0 if record["passed"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
