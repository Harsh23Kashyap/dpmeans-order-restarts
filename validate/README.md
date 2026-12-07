# validate

`validate_extension.py <run_dir> <out.json>`: recomputes the primary endpoint, per-set means, discordant count and verdict from `extension.json`, `progress.jsonl` and `analysis.json` in `<run_dir>`, and plants 6 corruptions that it must reject. It imports no producer module. On `results/extension-a1` it prints `passed=True checks 29 of 29, corruptions rejected 6 of 6`. Write `<out.json>` to a new path so the kept records stay untouched.
