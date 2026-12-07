# Environment setup on a fresh machine

1. Install uv (https://docs.astral.sh/uv/) and let it fetch Python 3.12.
2. From this folder: `UV_PROJECT_ENVIRONMENT=../.venv uv sync --frozen` installs the exact versions in `uv.lock`.
3. Download the 8 input files listed in `../FEASIBILITY.md` into `<root>/cache/datasets/uci/` (the path `src/dpmeans.py` reads, three levels above `src/`) and check each sha256.
4. Run `../.venv/bin/python -m pytest -q ../tests`; all tests should pass.
5. The baseline is `scripts/run_baseline.py <out_dir> [--raw]`; the sealed extension is `scripts/run_extension.py <out_dir>`, which refuses to run if the seal in `results/freeze.json` is broken.
