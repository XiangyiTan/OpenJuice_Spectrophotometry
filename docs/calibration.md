# Calibration and analysis

### Optical reference

These are commissioning instructions and provisional checks. The archived study does not establish that every check was performed on every occasion.

1. Mark a non-optical face of a clean cuvette for orientation. The aperture extends to 25 + 15/2 = 32.5 mm above the seat. Mark a fill line above this height, allowing clearance to fit the cuvette cap. Fill to the line outside the instrument with distilled or deionised water. Remove bubbles, cap and dry the exterior. Insert fully with the transparent faces across the beam and replace the opaque cover.
2. With **Live** stopped and the fixed preset in A5 applied, select **New CSV**. Enter a **Sample ID** such as `water-start`. The program assigns `blank_id` automatically. Set **Water scans** to 5 or more and select **Set water blank**. Each source has a separate LEDs-off reading. The reference for each channel is the mean of its illuminated water counts minus their respective dark counts. Each repeat has a separate capture ID. Samples reference this set by `blank_id`.
3. For each source and band, divide the dark-corrected sample signal by its corresponding reference to obtain transmittance $T$. Apparent absorbance is $-\log_{10} T$. Retain values of $T>1$ for diagnosis. The study scorer rejects any non-zero dark register, negative count or count ≥19,600 (98% of 20,000) in the final dark/light pairs. It requires at least 10 corrected counts for both sample and reference in 14 core channels. The nominal wavelengths in nm are B (450, 475), G (450, 475, 515, 550, 555), R (555, 600, 640) and W (515, 555, 600, 640).
4. In a commissioning file, **Capture** five further water scans without moving the cell. Repeat after reinsertion. Check source by source for mean $T$ between 0.95 and 1.05 and coefficient of variation $100s/\bar T$ below 5%, with $s$ the sample standard deviation. Aim for retained water counts below 90% of full scale. Record failures and investigate using Table A3. A weak channel cannot be repaired by substituting zero absorbance.
5. Reblank after changing settings or illumination, disturbing the optics, reconnecting or opening another CSV. Check water at least every ten sample captures and at the end. Investigate drift over 5% and flag the affected interval. Preserve the complete raw record. Keep control captures separate from the juice-only prediction input, retaining the linked blank rows in each input copy.

**Worked check.** If five corrected water readings average 1,000 counts and the corrected sample gives 500 counts, T = 0.500 and A = 0.301. A zero signal has no finite absorbance. Preserve the raw file and investigate the light path.

### Juice calibration and prediction

Water sets the optical baseline. To check transfer to another build, use known juice fractions prepared by volume. For example, dilute 3.00 mL of stock to 10.00 mL final volume for nominal 30% v/v. Record product, batch, volumes, preparation ID, date, blank and exposure. Check blackcurrant, orange and pineapple at 10% intervals from 10 to 100% v/v, with undiluted stock at 100%. Mix consistently and control time to settling. Keep repeats of the same preparation together and reserve independent preparations and days for assessment. Recalibrate if changing stock or optics shifts the controls. This is a replication procedure, independent of the historical measurements.

The dashboard's **Auto detect** loads `analysis/model_v1/model.json`. The study uses a separate offline model. First [unpack the study inputs](reproduce.md) in a fresh copy. To reproduce the historical folds, exclusions and first/last capture rules, run the first two commands below in a working copy. The third command applies the all-days refit to an example recording. Substitute the path of a compatible raw CSV to score another recording. Load only trusted local model files.

```powershell
.\.venv\Scripts\python.exe -m analysis.juice_study.run
.\.venv\Scripts\python.exe -m analysis.juice_study.verify
.\.venv\Scripts\python.exe -m analysis.juice_study.predict openjuice_data/blackcurrent-1212.csv
```

In `analysis/juice_study/results/`, inspect `audit.csv` and `day_nested/predictions.csv`. The inference command reads `all_days.joblib`, fitted on all 138 groups. It pools by sample ID and blank, checks the raw pairs, aggregates spectral features by their medians and returns the estimated class, bounded fraction in percent and nearest nominal level. A malformed scan or a near-water group can stop the file. Use a unique label per preparation. As a software check, the example should return 20 rows. For `blackcurrent20a` the recorded refit predicts blackcurrant, 21.293% v/v, rounded level 20%. This checks numerical reproduction only. The 10–100% range and three named juices define its intended scope.

[Full manual and numbered sections A1–A9](../docs/manual.md) · [Project home](../README.md)
