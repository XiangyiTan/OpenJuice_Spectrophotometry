# Reproduce the juice study without hardware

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

Run each command in order. Stop at any traceback. The first command uses simulated serial traffic and recorded frames. The remainder fit and check the offline study model.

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
| Raw to grouped data | 1,688 accepted juice scans, 138 groups, 90 day × juice × fraction combinations |
| Verification | Source hashes, stored scores, 75 count tables and raw/prepared refit agreement |
| `scores.csv`, method `day_nested`, subset `All` | 129 correct types, 71 correct nearest levels, 67 both, mean absolute error 8.1751 percentage points |
| Example prediction | 20 rows. `blackcurrent20a` gives blackcurrant, 21.293% v/v, level 20 |

Read `audit.csv` for exclusions and `day_nested/predictions.csv` for each held-out group. Each outer fold withholds one recording day (8, 11 or 12 December). Model selection uses the remaining days. Repeated readings of one preparation cannot substitute for independent samples. The 138 groups include repeat series and the results cover three days only.

For a new raw file follow [A6](manual.md#a6-calibration-and-analysis). Replace the final argument with its path. Use only the locally generated `all_days.joblib`. This refit has already seen the archived example. Its predictions check the processing steps and cannot estimate generalisation. The dashboard's real-time model has a separate [JSON file](../analysis/model_v1/model.json).

**If a check fails**, confirm the project root, interpreter and archive hash. Restore a clean copy if a spreadsheet application resaved any CSV. Missing `candidate.json` means the source checkout is incomplete. For a settings or frame error, inspect the raw file for R, G, B, W dark/data pairs after ignoring PREVIEW rows. Never fill missing counts with zeros. A near-water rejection requires a control check before repeating the measurement.
