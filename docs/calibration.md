# Calibration protocol

**Status:** procedure specified before assembled-device testing. Numerical acceptance targets below are provisional engineering checks, not measured performance claims.

## 1. Prepare the instrument

- Use a clean, capped transparent cuvette with a nominal 10 mm optical path; confirm its specification. Use the same cuvette type, orientation and fill height throughout. Mark one non-optical face; fill to at least 30 mm above the seat so the beam (25 mm above the seat) passes through liquid. Remove external droplets, bubbles and fingerprints.
- Place the instrument on a stable bench, connect USB, start the matching protocol-v2 dashboard and select New CSV. Record the firmware revision, date, cuvette specification, LED cartridge and room conditions.
- Select White or Sequential RGB to match the fitted cartridge. Keep the lid closed. Do not select a source that is not fitted.
- Starting at 16× gain, acquire repeated water scans until stable. The optics must remain unchanged for all later samples.

## 2. Characterise the dark and choose gain

1. With the capped water cuvette in place, capture five scans. Inspect the saved dark registers for each source.
2. Repeat with ambient room lighting changed while keeping the lid closed. Investigate any systematic change beyond the observed repeat noise; improve baffling or shield the OLED and sensor indicator before proceeding.
3. Examine raw illuminated levels for water and the darkest representative juice. Firmware integration is approximately 27.8 ms per integration, nominal full scale 10,000 counts. Use the reported per-frame full scale rather than assuming a constant.
4. Start at 16× and reduce gain if a useful band approaches saturation (dashboard clips at 98% of full scale); aim initially for water readings below 90% of full scale. Increase gain only when there is headroom. Lock gain once selected. The dashboard omits corrected sample or blank signals below 10 counts; bands with no useful source illumination must not be interpreted as valid absorption data.

## 3. Establish a water reference

1. Stop Live, insert fresh water, close the lid and enter a unique blank ID in the sample field.
2. Press Set water blank. In Sequential RGB this acquires three source-specific dark/light pairs.
3. Confirm that Transmittance is available. Leave the reference in place and use Capture to record five independent water checks with distinct IDs. As an initial target, retain bands with mean transmittance within 0.95–1.05 and repeat coefficient of variation below 5%; report measured deviations and justify any excluded bands.
4. Save these CSV rows. If checks fail, inspect alignment, gain, bubbles and leakage. Correct the problem, then establish a new blank and repeat the checks.

For each wavelength band and illumination independently:

```
S = sample illuminated counts - sample dark counts
B = blank illuminated counts - blank dark counts
T = S / B
A = -log10(T)
```

T is dimensionless; T × 100 is percentage transmission. A is dimensionless apparent absorbance. Do not clamp T above one to one; small negative A can indicate noise or reference drift. Exclude clipped or weak bands and retain their raw data. A channel centre wavelength is not a continuous-resolution spectral measurement.

## 4. Verify repeatability and drift

- Capture five water scans without moving the cuvette, then five after removing and reinserting it in the marked orientation. Compare mean, standard deviation and coefficient of variation by source and wavelength.
- Repeat a water check at least every ten sample captures, after changing cartridge, and at session end. Compare against the initial blank; if drift exceeds the initial 5% target in retained bands, pause, investigate and reblank. Record the new blank ID and flag affected samples for retesting.
- Always reblank after reconnecting, changing gain, starting a new CSV, changing illumination hardware or disturbing the geometry. Blanks are session-specific and source-specific.

## 5. Calibrate juice predictions

Optical referencing alone does not estimate juice fraction or identify juice types. Use the [experimental plan](build-plan.md) and [sample manifest](../data/sample_manifest.csv). Prepare known volume fractions with a consistent procedure, independently prepare replicates, measure them with the locked settings and retain the source-specific features. Avoid putting repeated scans of the same preparation into both training and test sets. Assess classification and concentration estimates on held-out preparations and compare matched samples with the laboratory instrument.

Record actual dilution volumes, juice identities, stock batch, replicate and capture IDs. Save the raw CSV with the manifest, calibration checks, excluded bands, model configuration and validation results. Until that dataset is collected, the instrument reports optical measurements only.

## 6. Acceptance record

| Check | Initial target | Result |
| --- | --- | --- |
| Dark leakage | No systematic ambient-dependent change beyond repeat noise | Pending |
| Raw water signal | Below 90% full scale on retained bands | Pending |
| Corrected signals | At least 10 counts; not saturated | Pending |
| Water verification | Mean T 0.95–1.05; CV below 5% | Pending |
| Reinsertion and session drift | Quantify; investigate >5% changes | Pending |
| Juice model / reference comparison | Report held-out metrics and limitations | Pending |

These targets are proposed screening criteria, not a validated accuracy specification.
