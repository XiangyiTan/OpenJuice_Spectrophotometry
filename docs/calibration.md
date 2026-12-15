# Calibration and analysis

Start with a connected instrument and a clean **4.5 mL rectangular cuvette**. Capacity describes the cell, not the volume required for every reading. The original model and optical path are unconfirmed. For replication, select a nominal 10 mm optical path, verify it on the packaging and use the same cell type throughout.

### 1. Fix the settings

Stop **Live** and **Auto detect**. Choose **Sequential RGBW** → **RGB 8x / W 1x** → **55.6 ms** → **Apply**. Select **New CSV** and choose a fresh file. For commissioning use a separate file from the juice measurements.

### 2. Record the water blank

1. Mark one non-optical side so the cell always faces the same way. Mark a fill line above **32.5 mm from the seat** to cover the full 15 mm bore centred at 25 mm.
2. Fill with distilled or deionised water away from the enclosure. Remove bubbles, fit the cap and wipe the optical windows dry.
3. Seat the cell fully with the clear faces across the beam. Fit the opaque cover.
4. Enter `water-start` under **Sample ID**, set **Water scans** to at least **5** and press **Set water blank**. Wait for the series to finish. Each scan has its own `capture_id`. The software assigns the shared `blank_id`.

### 3. Check the blank before accepting samples

Leave the water cell in place. Change **Sample ID** to `water-fixed` and press **Capture** five times, waiting for each scan to finish. Remove and reinsert the cell in the same orientation. Repeat five captures as `water-reseated`. Use these independent readings to test the blank.

| Check | Acceptance guide | If it fails |
|---|---|---|
| Mean water transmittance per band in each set | 0.95–1.05 | Check orientation, fill height and fingerprints. Reblank. |
| Variation within each five-scan set | 100 × sample standard deviation of T / mean T below 5% | Check for movement, bubbles and loose LEDs. |
| Water signal | Aim below 18,000 counts (90% of full scale) | Check gain and alignment. A changed exposure requires recalibration. |
| Final dark and light registers | Study requires zero dark counts and all counts in 0–19,599 | Inspect shielding and clipping. Keep the original file. |
| Corrected water and sample signals | At least 10 counts in each core channel | Inspect illumination. Flag a persistently opaque sample. |

The first three rows are commissioning targets. The last two describe the study software checks. The 14 core channels, in nm, are **B** 450, 475 · **G** 450, 475, 515, 550, 555 · **R** 555, 600, 640 · **W** 515, 555, 600, 640.

For each source and band, subtract the paired dark count from the illuminated count. Divide the corrected sample by the mean corrected water signal to get transmittance **T**. Apparent absorbance is **−log₁₀(T)**. For example, 500 corrected counts against 1,000 for water gives T = 0.500 and absorbance = 0.301. Retain T above 1 for diagnosis. A zero signal has no finite absorbance.

### 4. Prepare and measure known dilutions

<img src="photos/samples.jpeg" width="460" alt="Rack of rectangular cuvettes arranged by dilution and juice on 12 December">

*Sample rack used on 12 December 2026. The offline study covers blackcurrant, orange and pineapple. Use the recorded sample IDs to identify the analysed series.*

1. Prepare 10–100% stock by volume in ten percentage point steps. For 30%, dilute 3.00 mL of stock to **10.00 mL final volume** in a separate vessel. Transfer only enough to reach the cuvette fill line. Use undiluted stock for 100%.
2. Record the product, batch, volumes, preparation ID and date. Mix consistently and keep the delay before reading constant. Reserve independent preparations and days for testing.
3. Open a new measurement CSV and **repeat step 2** to put the matching blank in that file. Check a known dilution before measuring unknowns.
4. Enter a unique **Sample ID**, insert the clean, dry, filled cell and replace the light cover. Select **Capture** for one scan or **Repeat 10** for ten. Leave the cell still until completion.
5. Check water every ten sample captures and at the end. If T drifts by more than 5% from unity, flag the interval, investigate and reblank before repeating affected samples. Reblank after changing settings, disturbing optics, reconnecting or opening a new file.
6. Preserve the original CSV. For prediction, make a copy with juice captures and their linked blank rows. Exclude water checks and other control samples from that copy. Keep repeated scans from one preparation together.

### 5. Compare against a reference instrument

<img src="photos/reference.jpeg" width="460" alt="Evolution 220 and computer showing reference spectra alongside the cuvette rack">

*Laboratory reference setup. The Evolution 220 recorded spectra for comparison with OpenJuice.*

For a repeat comparison, blank the reference instrument with the same water and match sample IDs, optical path, orientation and time after mixing. Save the exported spectra. Compare absorbance at the nominal sensor wavelengths and record any mismatch in bandwidth or geometry. Cloudy samples can scatter light differently into the two detectors. The [study archive](../study-inputs.zip) includes the three reference exports.

### 6. Choose the prediction workflow

**Immediate result.** Use [Auto detect](operation.md) with `analysis/model_v1/model.json`. Automatic results go into a separate history.

**Offline study.** Follow the [replay guide](reproduce.md) in a clean copy to verify the archive, train and check the model. Then score your raw measurement copy from the project root, replacing the example filename as needed.

```powershell
.\.venv\Scripts\python.exe -m analysis.juice_study.predict openjuice_data/blackcurrent-1212.csv
```

Check the predicted type, estimated percentage and nearest level. The example should give 20 rows including blackcurrant at 21.293% for `blackcurrent20a`. The all-days refit already saw this example. Use `day_nested/predictions.csv` for held-out performance. Stop and inspect the raw pairs if the scorer reports a malformed scan or near-water group.

[Full manual and numbered sections A1–A9](../docs/manual.md) · [Project home](../README.md)
