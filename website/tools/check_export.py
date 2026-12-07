"""Check an exported split against the shipped data: provenance, claim ids, unit values and the stated differences."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def main(path):
    exp = json.load(open(path))
    data_path = next(p for p in CANDIDATES if os.path.exists(p))
    data = json.load(open(data_path))
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    problems = []
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("shipped data.json does not match its own sha256")
    if exp.get("schema") != 1:
        problems.append("schema is not 1")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 differs from the shipped data")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    ids = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= ids:
        problems.append("claim_ids missing or not in the shipped claims")
    unit = exp.get("unit", {})
    match = [u for u in data["units"] if u["set"] == unit.get("set") and u["seed"] == unit.get("seed")]
    if len(match) != 1:
        problems.append("unit not found once in the shipped data")
    elif match[0] != unit:
        problems.append("unit values differ from the shipped data")
    else:
        if abs(exp.get("nmi_difference", 1e9) - (unit["best_nmi"] - unit["single_nmi"])) > 1e-12:
            problems.append("nmi_difference does not equal best minus single NMI")
        if exp.get("set_mean_difference") != data["analysis"]["per_set"][unit["set"]]:
            problems.append("set_mean_difference differs from the sealed analysis")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
