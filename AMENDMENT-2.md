# Amendment 2: validator corruption test that changed nothing

Date: 2026-12-02. Written after the first validation record and before the second.

## What failed

`results/extension-validation.json` has `passed: false`. All 29 of 29 data checks passed; 6 of 7 planted corruptions were rejected. The one not rejected, "swap best and single arms on unit 7", swapped two identical arms: on that unit the best-of-10 run is the single-order run, so the swap left the data unchanged and no check could fail. The fault is in the test, not in the run outputs.

## Correction

`validate/validate_extension.py` drops that test, keeps the arm swap on the first unit where the two objectives differ, and now raises an error if any planted corruption leaves the data unchanged. No sealed file and no run output changed. The second record is `results/amendment-2-validation.json` (29 of 29 checks, 6 of 6 corruptions rejected). The first record is kept as written.
