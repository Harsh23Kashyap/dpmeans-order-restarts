# Amendment 1: create the output directory before the sealed runner starts

Date: 2026-12-02. Written after the first evaluation-cohort attempt and before the second.

## What failed

The first attempt (`results/extension/`, receipt `results/extension/receipt.json.gz`, return code 1, 3.1 seconds) crashed with `FileNotFoundError` on `results/extension/progress.jsonl`. `scripts/run_extension.py` appends to `<out_dir>/progress.jsonl` with `prt.integrity.append_progress`, which opens the file in append mode and does not create missing directories. The directory did not exist when the runner started; the launcher created it afterwards only to write the receipt.

The crash came after the first unit (Wine, split seed 100) was computed and before anything was written, so no result from that attempt exists. The attempt is kept as is.

## Correction

No sealed file changes. The second attempt creates a new, empty output directory first and then runs the same sealed command into it:

```
mkdir -p <package>/results/extension-a1
cd <root>/toolkit && python3 -m prt heavy -- <package>/.venv/bin/python <package>/scripts/launch.py <package>/results/extension-a1/receipt.json.gz -- <package>/.venv/bin/python <package>/scripts/run_extension.py <package>/results/extension-a1
<package>/.venv/bin/python <package>/scripts/analyze_extension.py <package>/results/extension-a1/extension.json
```

Seeds, cohort, methods, endpoint and analysis are unchanged. The runner still refuses to start if the seal is broken or `extension.json` already exists in the new directory.

## Effect on the protocol

None on the estimate: the failed attempt produced no numbers, so nothing was seen before the second attempt.
