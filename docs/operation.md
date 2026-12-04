# Quick-start: measuring a sample

This guide assumes an assembled and checked instrument. For first use or a new measurement session, follow the [calibration protocol](calibration.md).

1. Place OpenJuice on a level, dry bench. Plug its USB data cable into the computer.
2. [Start the dashboard](../dashboard/README.md), select the device's COM port and press Connect. If fitted, the OLED should show a status screen.
3. Press New CSV and choose a filename. Select White or Sequential RGB according to the installed LED. Do not change gain after calibration.
4. Fill the clean cuvette with water outside the enclosure, cap it, wipe the optical faces and insert it using its orientation mark. Close the cover.
5. Stop Live if running, enter a unique reference ID and press Set water blank. Wait for completion. Select Transmittance or Absorbance.
6. Remove the cuvette, replace the water with the sample (or use a matched clean cuvette), fill to the same height, cap, wipe and insert in the same orientation.
7. Enter the sample identifier and press Capture. Wait until the scan finishes. In RGB mode all three colours are measured automatically; do not open the lid mid-scan.
8. Check the chart for unexpected missing bands, SAT or LOW warnings. See [troubleshooting](troubleshooting.md) before repeating a failed scan.
9. Repeat for subsequent samples, with a new ID per preparation. Follow the periodic water checks in the calibration protocol. Live is useful for observation; use Capture for controlled measurements.
10. Stop acquisition, retain the CSV and sample manifest, close the application, disconnect USB and remove the cuvette. Clean and dry the cuvette outside the instrument.

## Understanding the screen

| Display | Meaning |
| --- | --- |
| Raw counts | Detector readings before background subtraction |
| Dark corrected | Detector signal after subtraction |
| Transmittance | Fraction of water-reference light transmitted |
| Absorbance | Negative logarithm of transmittance |
| SAT / LOW | Signal clipped / too weak for reliable calibrated values |

The OLED retains the last completed frame while a new scan is acquired. The PC chart joins discrete sensor bands as a visual guide. The current firmware does not identify a juice or report a validated concentration.

**Liquid precautions:** never pour into the enclosure, force a cuvette into the holder or operate wet electronics. Disconnect USB immediately if liquid enters the enclosure; dry and inspect before reconnecting.
