import json
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "src"), os.path.join(HERE, "..", "scripts")]

import dpmeans as dm
import analyze_extension as ax
import run_extension as rx


def blobs(seed=0):
    rng = np.random.default_rng(seed)
    X = np.vstack([rng.normal(c, 0.1, size=(20, 2)) for c in ((0, 0), (5, 0), (0, 5))])
    return X, np.repeat([0, 1, 2], 20)


def test_huge_lambda_gives_one_cluster():
    X, _ = blobs()
    z, C, _, _ = dm.dp_means(X, 1e9, np.arange(len(X)))
    assert len(C) == 1 and set(z) == {0}


def test_separated_blobs_recovered():
    X, y = blobs()
    r = dm.run_dp(X, y, dm.farthest_first_lambda(X, 3), seed=1)
    assert r["k"] == 3 and r["nmi"] > 0.99


def test_objective_matches_definition():
    X, _ = blobs()
    z, C, obj, _ = dm.dp_means(X, 4.0, np.arange(len(X)))
    assert obj == pytest.approx(((X - C[z]) ** 2).sum() + 4.0 * len(C))


def test_best_of_never_worse_objective():
    X, y = blobs(3)
    r = dm.run_dp_best_of(X, y, 2.0, seed=5, restarts=5)
    assert r["objective"] <= r["single_objective"] + 1e-9


def test_all_datasets_load():
    for name in dm.DATASETS:
        X, y = dm.load(name)
        assert len(X) == len(y) and np.isfinite(X).all()


def test_analysis_verdicts():
    tie = [{"dataset": "a", "best": {"nmi": 0.5 + d, "single_nmi": 0.5, "objective": 1.0, "single_objective": 2.0}} for d in np.tile([0.001, -0.001], 40)]
    assert ax.analyze(tie, n_boot=200)["verdict"] == "tie"
    few = [{"dataset": "a", "best": {"nmi": 0.5, "single_nmi": 0.5, "objective": 1.0, "single_objective": 1.0}} for _ in range(50)]
    r = ax.analyze(few, n_boot=200)
    assert r["verdict"].startswith("inconclusive") and not r["mechanism_pass"]


def test_runner_refuses_without_seal(tmp_path):
    with pytest.raises(SystemExit, match="no seal"):
        rx.preflight(str(tmp_path), pkg=str(tmp_path))


def test_runner_refuses_overwrite(tmp_path):
    os.makedirs(tmp_path / "results")
    (tmp_path / "f.txt").write_text("x")
    import hashlib
    seal = {"files": {"f.txt": hashlib.sha256(b"x").hexdigest()}}
    (tmp_path / "results" / "freeze.json").write_text(json.dumps(seal))
    out = tmp_path / "out"
    out.mkdir()
    rx.preflight(str(out), pkg=str(tmp_path))
    (out / "extension.json").write_text("{}")
    with pytest.raises(SystemExit, match="overwrite"):
        rx.preflight(str(out), pkg=str(tmp_path))


def test_runner_refuses_broken_seal(tmp_path):
    os.makedirs(tmp_path / "results")
    (tmp_path / "f.txt").write_text("changed")
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"f.txt": "0" * 64}}))
    with pytest.raises(SystemExit, match="seal broken"):
        rx.preflight(str(tmp_path), pkg=str(tmp_path))
