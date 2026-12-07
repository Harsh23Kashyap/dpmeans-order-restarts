# Feasibility

## Tools

- Python 3.12.13 (uv managed), numpy 2.2.6, scipy 1.15.3, scikit-learn 1.6.1, pytest 8.3.5. Pins in `environment/pyproject.toml`, full lock in `environment/uv.lock` (sha256 5dfe48889d6401fd39bdd0d0d6b545d6f5a657749d96ede6da5711ecab0e3463).
- uv 0.11.31.

## Install commands used

```
cd environment
UV_CACHE_DIR=<root>/cache/uv uv lock
UV_CACHE_DIR=<root>/cache/uv UV_PROJECT_ENVIRONMENT=<package>/.venv uv sync --frozen
```

## Inputs (shared cache, `cache/datasets/uci/`)

| File | Source | sha256 |
|---|---|---|
| 109.zip | https://archive.ics.uci.edu/static/public/109/wine.zip | 2bae62c4481220623579d4c4fb36b55652b6b75e06e49fa1981b8198362dfdab |
| 53.zip | https://archive.ics.uci.edu/static/public/53/iris.zip | d11fe30213d36434a0879aab7cb00ce3c812eb7ba2495874438abff7b7b762e9 |
| 91.zip | https://archive.ics.uci.edu/static/public/91/soybean+small.zip | d43a282da82eeb4f93b7c98dbe1dbfee98fe533274b0e12f838fda1fac8d5270 |
| 19.zip | https://archive.ics.uci.edu/static/public/19/car+evaluation.zip | 1559d51dcf327f4f8c71b711ceed7fd95a382fc8d8e1998667f4f23b82860403 |
| 12.zip | https://archive.ics.uci.edu/static/public/12/balance+scale.zip | 4f8ec31ea68c2f9e63f397b4c24cc1e345022b6886ab8f1bd69dd359b230125e |
| 14.zip | https://archive.ics.uci.edu/static/public/14/breast+cancer.zip | 28062914fae034311a75eb061ef30d4d968fb1744dad49568c35b72dcf828de4 |
| 149.zip | https://archive.ics.uci.edu/static/public/149/statlog+vehicle+silhouettes.zip | 66ca807d5be5e3403cf035a579e85113880c3019d6cde825670deff05a4a71e0 |
| pima-openml37.arff | https://openml.org/data/v1/download/37/diabetes.arff | 4eddd5b2b64679e8888348e306520a393d6a28e1ddc9643cfb76fc5d912d6d40 |

Total download 98 KB. Row counts after loading: Wine 178, Iris 150, Pima 768, Soybean 47, Car 1,728, Balance Scale 625, Breast Cancer 286, Vehicle 846.

## Preflight

- `pytest tests` : 9 of 9 passed (2026-12-02).
- Development baseline (8 sets x 10 splits x 2 methods) finished in seconds on CPU; see `results/baseline-dev/receipt.json.gz`.
- Extension cost estimate: 8 sets x 20 splits x (10 DP-means orders + 11 k-means fits), under 5 minutes CPU.
