"""Write public/data.json from validated results only. Fails if a live validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
SETS = ["wine", "iris", "pima", "soybean", "car", "balance", "breast_cancer", "vehicle"]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    return json.load(open(os.path.join(PKG, rel)))


def superseded():
    path = os.path.join(PKG, "results", "validation-disposition.json")
    if not os.path.exists(path):
        return set()
    return {s["record"] for s in json.load(open(path))["superseded"]}


def check_validations():
    old = superseded()
    live = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json") and f not in old]
    assert live, "no live validation results"
    for name in live:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    return sorted(live)


def unit_rows(ext):
    rows = []
    for u in ext["units"]:
        b = u["best"]
        rows.append({
            "set": u["dataset"], "seed": u["seed"], "lambda": u["lambda"],
            "single_nmi": b["single_nmi"], "best_nmi": b["nmi"],
            "single_objective": b["single_objective"], "best_objective": b["objective"],
            "single_k": b["single_k"], "best_k": b["k"], "km1_nmi": u["km1_nmi"],
        })
    return rows


def build():
    live = check_validations()
    claims = load("claims.json")["claims"]
    ext = load("results/extension-a1/extension.json")
    ana = load("results/extension-a1/analysis.json")
    sec = load("results/secondary-summary.json")
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "validations": live,
        "sets": SETS,
        "analysis": {k: ana[k] for k in ("estimate", "ci95", "units", "verdict", "per_set", "discordant", "mechanism_objective_lower")},
        "set_means": {s: sec["per_set"][s] for s in SETS},
        "units": unit_rows(ext),
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return data


def main():
    data = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
