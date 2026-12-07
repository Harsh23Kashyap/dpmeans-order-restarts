"""DP-means (Kulis and Jordan, ICML 2012, Algorithm 1), the farthest-first lambda heuristic, and Table 1 data loaders."""
import io
import os
import zipfile

import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import normalized_mutual_info_score

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "cache", "datasets", "uci"))

DATASETS = ["wine", "iris", "pima", "soybean", "car", "balance", "breast_cancer", "vehicle"]

INPUT_SHA256 = {
    "109.zip": "2bae62c4481220623579d4c4fb36b55652b6b75e06e49fa1981b8198362dfdab",
    "53.zip": "d11fe30213d36434a0879aab7cb00ce3c812eb7ba2495874438abff7b7b762e9",
    "91.zip": "d43a282da82eeb4f93b7c98dbe1dbfee98fe533274b0e12f838fda1fac8d5270",
    "19.zip": "1559d51dcf327f4f8c71b711ceed7fd95a382fc8d8e1998667f4f23b82860403",
    "12.zip": "4f8ec31ea68c2f9e63f397b4c24cc1e345022b6886ab8f1bd69dd359b230125e",
    "14.zip": "28062914fae034311a75eb061ef30d4d968fb1744dad49568c35b72dcf828de4",
    "149.zip": "66ca807d5be5e3403cf035a579e85113880c3019d6cde825670deff05a4a71e0",
    "pima-openml37.arff": "4eddd5b2b64679e8888348e306520a393d6a28e1ddc9643cfb76fc5d912d6d40",
}


def _member(zip_name, member):
    with zipfile.ZipFile(os.path.join(ROOT, zip_name)) as z:
        return z.read(member).decode("latin-1")


def _rows(text, sep=","):
    return [ln.strip().split(sep) if sep else ln.split() for ln in text.splitlines() if ln.strip()]


def _labels(values):
    classes = sorted(set(values))
    return np.array([classes.index(v) for v in values])


def _one_hot(rows):
    cols = list(zip(*rows))
    blocks = []
    for col in cols:
        cats = sorted(set(col))
        blocks.append(np.array([[1.0 if v == c else 0.0 for c in cats] for v in col]))
    return np.hstack(blocks)


def load(name):
    """Return (X, y). Numeric features stay numeric, ordinal codes stay ordered, nominal features are one-hot."""
    if name == "wine":
        r = _rows(_member("109.zip", "wine.data"))
        return np.array([[float(v) for v in x[1:]] for x in r]), _labels([x[0] for x in r])
    if name == "iris":
        r = _rows(_member("53.zip", "iris.data"))
        return np.array([[float(v) for v in x[:4]] for x in r]), _labels([x[4] for x in r])
    if name == "pima":
        lines = open(os.path.join(ROOT, "pima-openml37.arff"), encoding="latin-1").read().splitlines()
        start = next(i for i, ln in enumerate(lines) if ln.strip().lower() == "@data") + 1
        r = [ln.split(",") for ln in lines[start:] if ln.strip() and not ln.startswith("%")]
        return np.array([[float(v) for v in x[:8]] for x in r]), _labels([x[8].strip() for x in r])
    if name == "soybean":
        r = _rows(_member("91.zip", "soybean-small.data"))
        return np.array([[float(v) for v in x[:-1]] for x in r]), _labels([x[-1] for x in r])
    if name == "car":
        order = [["vhigh", "high", "med", "low"], ["vhigh", "high", "med", "low"], ["2", "3", "4", "5more"],
                 ["2", "4", "more"], ["small", "med", "big"], ["low", "med", "high"]]
        r = _rows(_member("19.zip", "car.data"))
        return np.array([[float(order[j].index(v)) for j, v in enumerate(x[:6])] for x in r]), _labels([x[6] for x in r])
    if name == "balance":
        r = _rows(_member("12.zip", "balance-scale.data"))
        return np.array([[float(v) for v in x[1:]] for x in r]), _labels([x[0] for x in r])
    if name == "breast_cancer":
        r = _rows(_member("14.zip", "breast-cancer.data"))
        return _one_hot([x[1:] for x in r]), _labels([x[0] for x in r])
    if name == "vehicle":
        r = []
        for part in "abcdefghi":
            r += _rows(_member("149.zip", f"xa{part}.dat"), sep=None)
        return np.array([[float(v) for v in x[:18]] for x in r]), _labels([x[18] for x in r])
    raise KeyError(name)


def split(X, y, seed, frac=0.7, scale=True):
    """The paper's random 70% clustering split; the 30% validation part is only used for Gibbs, which is out of scope."""
    rng = np.random.default_rng(seed)
    idx = rng.permutation(len(y))[: int(round(frac * len(y)))]
    Xc = X[idx]
    if not scale:
        return Xc.copy(), y[idx]
    sd = Xc.std(axis=0)
    sd[sd == 0] = 1.0
    return (Xc - Xc.mean(axis=0)) / sd, y[idx]


def farthest_first_lambda(X, k):
    """Section 6.1: T starts at the global mean; k times add the point farthest from T; lambda is that last squared distance."""
    centers = [X.mean(axis=0)]
    d2 = ((X - centers[0]) ** 2).sum(axis=1)
    lam = 0.0
    for _ in range(k):
        j = int(np.argmax(d2))
        lam = float(d2[j])
        centers.append(X[j])
        d2 = np.minimum(d2, ((X - X[j]) ** 2).sum(axis=1))
    return lam


def dp_means(X, lam, order, max_iter=100):
    """Algorithm 1. Returns (labels, centers, objective, iterations). Points are visited in `order` every pass."""
    centers = [X.mean(axis=0)]
    z = np.zeros(len(X), dtype=int)
    for it in range(1, max_iter + 1):
        changed = False
        for i in order:
            C = np.asarray(centers)
            d2 = ((C - X[i]) ** 2).sum(axis=1)
            c = int(np.argmin(d2))
            if d2[c] > lam:
                centers.append(X[i].copy())
                c = len(centers) - 1
            if c != z[i]:
                z[i], changed = c, True
        used = np.unique(z)
        remap = {old: new for new, old in enumerate(used)}
        z = np.array([remap[v] for v in z])
        centers = [X[z == c].mean(axis=0) for c in range(len(used))]
        if not changed:
            break
    C = np.asarray(centers)
    obj = float(((X - C[z]) ** 2).sum() + lam * len(C))
    return z, C, obj, it


def run_dp(X, y, lam, seed):
    order = np.random.default_rng(seed).permutation(len(y))
    z, C, obj, it = dp_means(X, lam, order)
    return {"nmi": float(normalized_mutual_info_score(y, z)), "k": int(len(C)), "objective": obj, "iterations": it}


def run_dp_best_of(X, y, lam, seed, restarts):
    """Extension: `restarts` random orders, keep the run with the lowest DP-means objective (no labels used)."""
    runs = [run_dp(X, y, lam, seed * 1000 + r) for r in range(restarts)]
    best = min(runs, key=lambda r: r["objective"])
    return dict(best, single_nmi=runs[0]["nmi"], single_objective=runs[0]["objective"], single_k=runs[0]["k"])


def run_kmeans(X, y, k, seed, n_init=1):
    km = KMeans(n_clusters=k, init="k-means++", n_init=n_init, random_state=seed).fit(X)
    return {"nmi": float(normalized_mutual_info_score(y, km.labels_)), "k": k, "inertia": float(km.inertia_)}
