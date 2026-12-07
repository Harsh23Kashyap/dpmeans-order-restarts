# scripts

- `run_baseline.py <out_dir> [--raw]`: development baseline, split seeds 0 to 9; `--raw` skips z-scoring.
- `run_extension.py <out_dir>`: the sealed extension (best-of-10 orders against one order, split seeds 100 to 119). Create `<out_dir>` first; it refuses to run if the seal is broken or `extension.json` already exists.
- `analyze_extension.py <extension.json>`: the preregistered primary analysis; prints JSON.
- `summarize_secondary.py <extension.json>`: per-set arm means and cluster counts (authored diagnostic, not part of the sealed analysis).
- `launch.py <receipt.json.gz> -- <command>`: runs a command and writes a gzip receipt.

`run_extension.py`, `analyze_extension.py` and `launch.py` are sealed.
