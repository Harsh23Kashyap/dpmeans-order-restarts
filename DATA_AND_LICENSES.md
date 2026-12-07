# Data and licenses

## Our code

MIT (`LICENSE`): `src/`, `scripts/`, `tests/`, `validate/`, `website/` source and build scripts, `environment/fetch_inputs.sh`.

## Paper

Kulis and Jordan, "Revisiting k-means: New Algorithms via Bayesian Nonparametrics", ICML 2012, arXiv 1111.0352v2, under the arXiv non-exclusive distribution license. The PDF is not redistributed here; the site and docs link to https://arxiv.org/abs/1111.0352 and quote only short facts (Table 1 values, the 5 of 8 summary).

## Data

None of the input files are redistributed in this repository. `environment/fetch_inputs.sh` downloads them and checks each sha256 (listed in `FEASIBILITY.md`).

| Data set | Source | License |
|---|---|---|
| Wine | https://archive.ics.uci.edu/dataset/109/wine | CC BY 4.0 |
| Iris | https://archive.ics.uci.edu/dataset/53/iris | CC BY 4.0 |
| Soybean (Small) | https://archive.ics.uci.edu/dataset/91/soybean+small | CC BY 4.0 |
| Car Evaluation | https://archive.ics.uci.edu/dataset/19/car+evaluation | CC BY 4.0 |
| Balance Scale | https://archive.ics.uci.edu/dataset/12/balance+scale | CC BY 4.0 |
| Breast Cancer | https://archive.ics.uci.edu/dataset/14/breast+cancer | CC BY 4.0 |
| Statlog (Vehicle Silhouettes) | https://archive.ics.uci.edu/dataset/149/statlog+vehicle+silhouettes | CC BY 4.0 |
| Pima Indians Diabetes (OpenML 37, "diabetes" v1) | https://www.openml.org/d/37 | "Public" per OpenML metadata |

The results files (`results/`) and the site's `data.json` hold derived numbers only (NMI, objective values, cluster counts per split), with credit to the UCI Machine Learning Repository and OpenML as required by CC BY 4.0.

## Dependencies

Python: numpy 2.2.6 (BSD 3-Clause), scipy 1.15.3 (BSD 3-Clause), scikit-learn 1.6.1 (BSD 3-Clause), pytest 8.3.5 (MIT), pinned in `environment/uv.lock`. Site build: Vite and TypeScript (MIT), development only, not shipped. See `THIRD_PARTY_NOTICES.md`.
