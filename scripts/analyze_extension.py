"""Primary analysis from PROTOCOL.md: mean of per-set mean paired NMI differences, split-level bootstrap within sets."""
import json
import sys

import numpy as np

MARGIN = 0.01


def analyze(units, n_boot=10000, seed=0):
    sets = sorted({u["dataset"] for u in units})
    diffs = {s: np.array([u["best"]["nmi"] - u["best"]["single_nmi"] for u in units if u["dataset"] == s]) for s in sets}
    est = float(np.mean([d.mean() for d in diffs.values()]))
    rng = np.random.default_rng(seed)
    boots = [np.mean([rng.choice(d, len(d)).mean() for d in diffs.values()]) for _ in range(n_boot)]
    lo, hi = (float(v) for v in np.percentile(boots, [2.5, 97.5]))
    discordant = int(sum((np.abs(d) > 1e-12).sum() for d in diffs.values()))
    if discordant < 30:
        verdict = "inconclusive (discordant pairs under 30)"
    elif lo > 0 and est >= MARGIN:
        verdict = "improvement"
    elif hi < 0 and est <= -MARGIN:
        verdict = "harm"
    elif -MARGIN < lo and hi < MARGIN:
        verdict = "tie"
    else:
        verdict = "inconclusive"
    lower = sum(u["best"]["objective"] < u["best"]["single_objective"] - 1e-9 for u in units)
    return {"estimate": est, "mechanism_objective_lower": int(lower), "mechanism_pass": lower >= 0.3 * len(units), "ci95": [lo, hi], "discordant": discordant, "units": len(units), "verdict": verdict,
            "per_set": {s: float(d.mean()) for s, d in diffs.items()}}


if __name__ == "__main__":
    data = json.load(open(sys.argv[1]))
    print(json.dumps(analyze(data["units"]), indent=1))
