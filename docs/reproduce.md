# Reproduce the OpenJuice Spectrophotometer results

## V5 evidence package

Read the [release terms](licensing.md) before using the historical files. [Download the V5 analysis ZIP](https://raw.githubusercontent.com/XiangyiTan/OpenJuice_Spectrophotometry/main/releases/v5/OpenJuice-Spectrophotometer-v5-Analysis.zip) and compare its [SHA-256](../releases/v5/SHA256SUMS.txt) before extraction. Use PowerShell in the download directory.

```powershell
$zip = "OpenJuice-Spectrophotometer-v5-Analysis.zip"
$expected = "37d0be732366cace10b80402aa022a786305e76191b5c5489ceb86fefcd2109c"
if ((Get-FileHash $zip -Algorithm SHA256).Hash -ne $expected) { throw "Download the V5 ZIP again" }
Expand-Archive -LiteralPath $zip -DestinationPath .\oj-v5
Set-Location .\oj-v5
```

Choose an unused, short destination. Read **START-HERE.md** at the extracted root. These tests need neither hardware nor a graphical desktop. Use Python 3.12 (tested with 3.12.4). If the Windows launcher is missing, replace `py -3.12` with your interpreter, for example `& "C:\Python312\python.exe"`. On macOS or Linux compare `shasum -a 256` with the published hash, unzip into a new folder and use the commands in **START-HERE.md**.

```powershell
py -3.12 -B verify_supplement.py
py -3.12 -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements-study.txt
& $py -m pip check
& $py -B verify_supplement.py --full
```

The first command uses only the standard library. It checks 416 SHA-256 entries and 72 original Git blobs. The full run repeats date-fold selection and refitting. Both should exit with code 0 and end with **PASS selected checks**. The full log must also show **PASS V4_ROBUSTNESS_RESULTS.csv (4 rows)**. Stop at the first failure. For a hash error, start again from the intact ZIP. Do not regenerate files in that extraction.

| Check under `verification/v5/` | Expected result |
|---|---|
| `V4_BLANK_AGE_RESULTS.csv` | 92/138 group medians exceeded the 293.6 s water trial. This measures time coverage only. |
| `V4_COUNT_STRESS_RESULTS.csv` | Simulated +1 and −1 count at 475 nm gave 119 and 115 correct types. At fixed fits and references, 29 groups changed type in at least one direction. |
| `V4_ROBUSTNESS_RESULTS.csv` | Excluding nine groups from scoring gave 123/129 and 7.49 pp MAE. Excluding them before selection gave 120/129 and 7.62 pp. Refitting without all twelve flagged groups gave 117/126 and 7.80 pp. |

The V4 filenames record the origin of the checks. The primary analysis retains all 138 groups. Both revised assembly images are in `figures-v5/`. For the separate saved-event and trigger checks, follow **START-HERE.md** in another fresh extraction. See [results and limitations](performance-report.md).

## Rebuild the original core study

Use a separate [archived source checkout](https://github.com/XiangyiTan/OpenJuice_Spectrophotometry/tree/b34613458f0a474f1afda7f41e7a445b1cc47e4b) for the following workflow. The quick verification commands above apply to the V5 evidence ZIP only.

Start in a **fresh** checkout or extracted GitHub ZIP. Do not extract into a working instrument folder. The archive includes historical detection logs and validation tables, and a new run writes results. Keep a separate folder for future captures.

## 1. Prepare Python and verify the inputs

Use Python 3.12.4 with Tk and PowerShell. On macOS or Linux use `python3.12` for setup and `.venv/bin/python` in place of the Windows interpreter below. The run was checked on Windows.

```powershell
py -3.12 -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements-study.txt
& $py -m pip check
$hash = (Get-FileHash study-inputs.zip -Algorithm SHA256).Hash
if ($hash -ne "bcf04b68d989cc52371e5d4e5680c2c5d8adc333b05a9f2ee56523b63a0c8d48") { throw "Check the archive revision" }
& $py -m zipfile -e study-inputs.zip .
```

The [22 archived files](../study-inputs.zip) include 11 study CSVs, bench and holder controls, detection records with their water references, two prior validation tables and three reference instrument exports. The prior preparation table fixes the group identities and review flags. The prior predictions supply a comparison model. Reference exports do not enter training. Preserve original spellings such as `blackcurrent` in paths. Keep the dashboard's validation rebuild separate because it can replace the prior tables.

## 2. Run the checks

Run each command in order. Stop at any traceback. The first command uses simulated serial traffic and recorded frames. The Tk dialog test needs a graphical desktop. On a headless machine, use the V5 route above for the numerical checks. The remainder fit and check the offline study model.

```powershell
& $py -m unittest discover -s dashboard -q
Copy-Item analysis/juice_study/results/sources.csv original-sources.csv
& $py -m analysis.juice_study.run
Compare-Object (Get-Content original-sources.csv) (Get-Content analysis/juice_study/results/sources.csv)
& $py -m analysis.juice_study.verify
& $py -m analysis.juice_study.predict openjuice_data/blackcurrent-1212.csv
```

## 3. Compare the outputs

All generated paths below are under `analysis/juice_study/results/`. Compare `sources.csv` against the [archived manifest](../analysis/juice_study/results/sources.csv) in the original checkout. The run rewrites the working manifest. `Compare-Object` should print nothing. Keep the archive hash above as an independent check.

| Check | Expected result |
|---|---|
| Dashboard | 13 tests pass |
| Raw to grouped data | 1,715 recorded drink scans, 27 exclusions, 1,688 retained scans, 138 groups, 90 day × juice × fraction combinations |
| Verification | Source hashes, stored scores, 75 count tables and raw/prepared refit agreement |
| `scores.csv`, method `day_nested`, subset `All` | 129 correct types, 71 correct nearest levels, 67 both, 90 joint hits within ±10 pp, mean absolute error 8.1751 pp |
| `scores.csv`, method `local_nested`, subset `All` | 130 correct types and 4.1883 pp MAE with same-day standards |
| Example prediction | 20 rows. `blackcurrent20a` gives blackcurrant, 21.293% v/v, level 20 |

Read `audit.csv` for exclusions and `day_nested/predictions.csv` for each held-out group. Each outer fold withholds one recording day (8, 11 or 12 December). Model selection uses the remaining days. Repeated readings of one preparation cannot substitute for independent samples. The 138 groups include repeat series and the results cover three days only.

For a new raw file follow [A6](manual.md#a6-calibration-and-analysis). Replace the final argument with its path. Use only the locally generated `all_days.joblib`. This refit has already seen the archived example. Its predictions check the processing steps and cannot estimate generalisation. The dashboard's real-time model has a separate [JSON file](../analysis/model_v1/model.json).

**If a check fails**, confirm the project root, interpreter and archive hash. Restore a clean copy if a spreadsheet application resaved any CSV. Missing `candidate.json` means the source checkout is incomplete. For a settings or frame error, inspect the raw file for R, G, B, W dark/data pairs after ignoring PREVIEW rows. Never fill missing counts with zeros. A near-water rejection requires a control check before repeating the measurement.
