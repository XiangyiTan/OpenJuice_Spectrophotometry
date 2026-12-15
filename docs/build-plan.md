# Build and evaluation plan

> **Historical planning notes.** The proposed samples, dimensions and purchase request predate the final RGBW build. Use the [current manual](manual.md), [cost estimate](bom.md) and [measured results](performance-report.md).

## Before data collection

- [x] Confirm the Nano 33 BLE Sense Rev2 and USB data cable.
- [ ] Obtain a course cuvette and measure its outside width, depth and usable window height. Confirm caps, pipettes or graduated measuring equipment, and black filament availability.
- [x] Design and print the enclosure, cuvette sleeve and interchangeable source mounts.
- [ ] Confirm final physical fit, alignment, cap closure and spill protection.
- [ ] Arrange reference spectrophotometer access and confirm the sample volume and cuvettes it accepts.
- [ ] Define CSV fields and prepare the sample manifest. Record sample ID, juice type, brand or lot, nominal juice fraction, independent preparation ID, replicate and measurement order.
- [ ] Draft the report introduction, scientific method and provisional design justification. Record decisions and source links as the design evolves.

## Bench characterisation and dataset

1. Power the Nano from USB and use its 3.3 V rail for both I²C modules and the external LED circuit. The AS7343 and OLED responded to the I²C scanner.
2. The transistor driver switches the LED from D6; the initial blink and four-channel spectral test succeeded. Upload the integrated firmware and use the PC dashboard for capture, live viewing and water blank calibration.
3. Assemble a temporary dark fixture. With fixed gain and integration time, compare dark readings, water blanks and the darkest juice. Check for clipping and readings near the dark floor. Repeat water blanks over time and after removing and reinserting the cuvette. Adjust alignment or integration time before fixing the geometry.
4. Freeze the optical geometry and acquisition settings after checking the printed enclosure with its cap installed. Keep photos and record changes against wiring and CAD revisions.
5. Collect the dilution dataset and benchmark matched samples on the lab instrument. Train simple models for juice type and concentration, then evaluate them on held-out preparations. Display validated predictions in the PC dashboard.

## Acquisition and evaluation

Log timestamp, measurement and preparation IDs, device and firmware revision, sensor gain and integration time, LED-off counts, LED-on counts, blank ID and quality flags. Keep the same settings within each blank and sample comparison. Keep repeated readings from one preparation together when splitting development and test data.

Start the pilot with apple, orange and pineapple and a nominal 0%, 20%, 40%, 60%, 80% and 100% v/v series, where 0% is the common water blank. Add independent preparations and randomise sample measurement order. Specify the supported juices and dilutions based on the pilot. Use a confusion matrix and accuracy for type, absolute error in percentage points for dilution, and repeatability for blanks and sample reinsertion. Track saturation, dark-floor failures and likely causes. Include a water blank at intervals to check drift.

### Suggested measurement matrix

| Test | Proposed procedure | Outcome |
| --- | --- | --- |
| Dark leakage | LED off, cover on; vary room lighting and OLED screen contents | Dark mean and SD by channel |
| Water blank stability | 10 captures without moving cuvette; repeat after 10 reinsertions | Within-position vs reinsertion repeatability |
| Exposure | Water and darkest juice at candidate gains | Valid channels and headroom |
| Dilution | Three juice types × five nonzero fractions × three independently mixed preparations × three captures | 135 sample captures per illumination mode; water blanks separately |
| Reference comparison | Same prepared samples on both instruments; record wavelength settings | Calibration agreement and systematic differences |
| Illumination comparison | White and sequential RGB on matched preparations with separate references | Held-out type accuracy and concentration error |

Use a measured total dilution volume appropriate to the actual cuvette. For example, for 10 mL total, 20% v/v means 2 mL juice and 8 mL water. Record measuring equipment and volume tolerances. Mix each independent preparation separately and randomise order. Use the manifest to join the instrument output to labels. Split by preparation, not individual repeated readings; reserve an entire preparation per type/fraction for test or use grouped cross-validation. A nearest-centroid classifier or logistic regression and per-type regression are reasonable starting points. Report a confusion matrix, accuracy and concentration MAE/RMSE in percentage points. Treat brands/lots outside the experiment as untested.

For apparent absorbance A = -log10(S/B), where S and B are dark-corrected counts, propagate independent uncertainties approximately as u(A) = sqrt((u(S)/S)^2 + (u(B)/B)^2)/ln(10). Estimate repeatability experimentally and consider correlations when sharing a blank. Include preparation and reference instrument uncertainty. Compare the reference spectrum at matched bands; where response curves are available, account for finite filter bandwidth rather than claiming pointwise equivalence. Discuss scattering, illumination variability, stray light and saturation in the report.
