# DP-means point-order restarts: an independent study

[Study website](https://harsh23kashyap.github.io/dpmeans-order-restarts/)

This project reimplements DP-means from Kulis and Jordan, "Revisiting k-means: New Algorithms via Bayesian Nonparametrics" (ICML 2012, arXiv 1111.0352v2), repeats the paper's Table 1 setup on 8 UCI sets, and tests one preregistered extension.

## Question

DP-means depends on the order in which points are visited. Does keeping the lowest-objective run out of 10 random point orders change NMI against class labels, compared with one random order?

## Finding

Tie. Over 160 units (8 UCI sets, 20 random 70% splits each, split seeds 100 to 119), best-of-10 minus single-order NMI averaged +0.0027 across the 8 per-set means, 95% bootstrap interval -0.0006 to +0.0061. The whole interval sits inside the preregistered tie margin of plus or minus 0.01. The target (at least +0.01 with the interval above 0) was missed.

Control: DP-means with one random order on the same split and lambda, the paper's procedure. It averaged 0.3075 NMI over the 8 sets; best-of-10 averaged 0.3102. Best-of-10 reached a strictly lower objective on 87 of 160 units (54%), so the restarts did change the partition, but NMI did not rise on average.

## What was reproduced, extended and built

- Reproduced: DP-means (Algorithm 1) in NumPy, the farthest-first lambda heuristic, and the Table 1 comparison with k-means. On 20 unseen splits per set, single-order DP-means was at or above one-init k-means on 3 of 8 sets; the paper's text reports 5 of 8. The paper does not pin down feature scaling, encoding, NMI variant or split draws, and we chose them, so this is a difference in setup, not a refutation.
- Extended and measured: the best-of-10-orders arm against the single-order control, under a protocol sealed before the run (`PROTOCOL.md`, `results/freeze.json`).
- Application: a static page where you pick a UCI set and split, read both arms, compare them with the set mean and one-init k-means, and export the split as JSON with provenance (package version, data sha256, claim ids). `website/tools/check_export.py` checks an export.

## Layout

- `src/`: DP-means, the lambda heuristic and data loaders.
- `scripts/`: baseline, sealed extension, primary analysis, a secondary summary and the receipt launcher.
- `tests/`: unit tests.
- `validate/`: an independent validator that reads raw outputs only.
- `results/`: every run, including failed first attempts and records that were superseded.
- `website/`: the static site and its data projection.
- `environment/`: pins, lockfile and setup notes.

## How to run

Commands run from this folder. The input files (98 KB in total) go in `cache/datasets/uci/` two levels above this folder; `environment/README.md` and `FEASIBILITY.md` list each URL and sha256.

```
cd environment && UV_PROJECT_ENVIRONMENT=../.venv uv sync --frozen && cd ..
.venv/bin/python -B -m pytest -q -p no:cacheprovider tests
.venv/bin/python -B validate/validate_extension.py results/extension-a1 "$(mktemp -d)/validation.json"
R="$(mktemp -d)" && .venv/bin/python -B scripts/run_extension.py "$R" && .venv/bin/python -B scripts/analyze_extension.py "$R/extension.json" > "$R/analysis.json" && shasum -a 256 "$R/extension.json"
cd website && npm ci && npm run build && npm run check && npm run preview
```

Expected: 9 of 9 tests pass; the validator prints `passed=True checks 29 of 29, corruptions rejected 6 of 6`; the rerun's `extension.json` has sha256 `c95c558951e08e4b429194afb88a02c4f3f0ae2b40c26fb0103cdbab928b8c44`; the projection check prints `projection check PASS`. `SITE_BASE` sets the site's base path (default `./`).

## Evidence labels

Each claim in `CLAIMS.md` and `claims.json` carries one label: `actual local execution` (run on the author's laptop), `separately implemented local validation` (the validator, written apart from the producer code), `clean rerun` (a second run into a new directory matched byte for byte: 640 of 640 NMI values), `unrun`.

## Failures kept on record

- The first extension attempt crashed after 3.1 seconds because its output directory did not exist and produced no numbers (`AMENDMENT-1.md`).
- The first validation record failed: 29 of 29 checks passed but 6 of 7 planted corruptions were rejected, because one corruption swapped two identical arms and changed nothing (`AMENDMENT-2.md`). The second record passes 29 of 29 checks and rejects 6 of 6.
- The z-scored baseline on 10 development splits fell outside the preregistered tolerance. Raw features met it, and the extension uses raw features; that choice was made after seeing the development results.

## Limits

- 8 small UCI sets, the farthest-first lambda and raw features only. Other lambda rules, scaled features, the Gibbs sampler, the hard HDP and large data were not tested.
- The interval covers split-to-split variation within these 8 fixed sets only.
- No literature search for prior work on order restarts was done.

## Licenses and credits

Our code is MIT licensed (`LICENSE`). The UCI sets are CC BY 4.0; Pima comes from OpenML data set 37, listed as "Public". See `DATA_AND_LICENSES.md`, `SOURCES.md` and `THIRD_PARTY_NOTICES.md`.

Built by Harsh Kashyap.

An independent study of "Revisiting k-means: New Algorithms via Bayesian Nonparametrics"; not affiliated with or endorsed by its authors.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
