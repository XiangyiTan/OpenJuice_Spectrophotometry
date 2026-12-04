# Operating and calibration procedure

1. Connect USB and start the [dashboard](../dashboard/README.md). Close Serial Monitor, select COM port and Connect.
2. Select the fitted White or Sequential RGB cartridge. Individual R/G/B modes are available for diagnostics.
3. Select New CSV and enter a sample ID from the [sample manifest](../data/sample_manifest.csv).
4. Start at 16× gain, inspect raw counts, then apply a suitable gain using the water blank and darkest expected sample. Avoid saturation and channels near the dark floor. Lock gain, geometry and fill height for a session.
5. With a clean water-filled cuvette and the cap seated, stop Live and select Set water blank. RGB records separate references for each colour. Repeat blank captures to assess stability.
6. Replace water with juice at the same fill and orientation. Capture; inspect raw, dark-corrected, transmittance or absorbance readings. Enter a new sample ID before the next preparation. Record periodic blanks to quantify drift.

```
T_i = (sample_on_i - sample_dark_i) / (blank_on_i - blank_dark_i)
A_i = -log10(T_i)
```

The result is apparent band absorbance. Filters have finite bandwidth and cloudy samples scatter light. The dashboard flags values near full scale and rejects corrected signals below ten counts in calibrated plots. Determine a defensible detection threshold experimentally. Reblank after reconnecting, changing gain, starting a new CSV or changing optical configuration.

CSV rows store UTC timestamp, capture ID, sample ID, kind, illumination code, gain, full scale, integration time, blank ID, 18 dark and 18 illuminated counts. Three RGB rows share a capture ID. Intermediate previews are visual only. Retain CSV and manifest together and record firmware commit, cartridge, settings and geometry.

The current output is a spectrum; prediction of juice type and fraction requires real labelled calibration data and held-out validation.
