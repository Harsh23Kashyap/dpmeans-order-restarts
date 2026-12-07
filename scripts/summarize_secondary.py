"""Per-set arm means and cluster counts from a finished extension run (authored diagnostic, not part of the sealed analysis)."""
import json
import statistics
import sys

ext = json.load(open(sys.argv[1]))
sets = {}
for u in ext["units"]:
    sets.setdefault(u["dataset"], []).append(u)

per_set = {}
for name, units in sets.items():
    per_set[name] = {
        "units": len(units),
        "dp_best10_nmi": round(statistics.mean(u["best"]["nmi"] for u in units), 4),
        "dp_single_nmi": round(statistics.mean(u["best"]["single_nmi"] for u in units), 4),
        "km_one_init_nmi": round(statistics.mean(u["km1_nmi"] for u in units), 4),
        "km_best10_nmi": round(statistics.mean(u["km10_nmi"] for u in units), 4),
        "dp_best10_clusters": round(statistics.mean(u["best"]["k"] for u in units), 2),
        "dp_single_clusters": round(statistics.mean(u["best"]["single_k"] for u in units), 2),
    }

summary = {
    "source": sys.argv[1],
    "per_set": per_set,
    "sets": len(per_set),
    "dp_single_at_or_above_km_one_init_sets": sum(v["dp_single_nmi"] >= v["km_one_init_nmi"] for v in per_set.values()),
    "dp_best10_at_or_above_km_best10_sets": sum(v["dp_best10_nmi"] >= v["km_best10_nmi"] for v in per_set.values()),
    "dp_best10_nmi_mean_of_sets": round(statistics.mean(v["dp_best10_nmi"] for v in per_set.values()), 4),
    "dp_single_nmi_mean_of_sets": round(statistics.mean(v["dp_single_nmi"] for v in per_set.values()), 4),
    "max_passes_used": max(u["best"]["iterations"] for u in ext["units"]),
}
json.dump(summary, sys.stdout, indent=1)
