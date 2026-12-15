# Troubleshooting

Use Table A3 before accepting a reading. Make wiring changes only with USB disconnected. Repeat the water and known-sample checks after a repair.

**Table A3. Fault isolation and recovery for this build.**

| Symptom | Check and corrective action |
|---|---|
| Python or import error | Run from the project root. If `py` is missing, substitute the path to Python 3.12. Install `requirements-study.txt` using the same virtual environment as the dashboard. Test Tk with `python -m tkinter` on a desktop. |
| Capture requests a blank | Check the selected gain, exposure and file. Repeat the [water blank](calibration.md) after applying settings or starting a new file. Wait for **Blanks: 4/4** in RGBW mode. |
| No PC connection | Use a data cable, close Serial Monitor, refresh the port and reselect the Nano. Check the paired sketch and dashboard. |
| No sensor or blank display | Check 3.3 V, common ground, A4/A5 and cable orientation. An I²C scan should find the sensor at 0x39 and the display at 0x3C or 0x3D. Reload the measurement sketch after a scanner sketch. |
| A colour is absent or swapped | Check common anode, individual resistors and D9–D11 mapping. For white, check D6, LED polarity, transistor pin order and base resistors. Test each source separately. |
| Light warning or non-zero dark | Reseat the cover and sensor. Shield the indicator, OLED and inlet. Check with changing room light. A dark room can hide an open cover because there is no lid switch. |
| Clipping, weak signal or unstable water | Check the preset, reference, seating, beam height, bubbles and fingerprints. Inspect the aperture and LED positions. A gain change requires a new blank and invalidates the study profile. |
| Detector waits indefinitely | Remove the cell until the empty prompt appears. The stored empty profile is 292, 433, 343 and 197 corrected counts at 515, 555, 600 and 640 nm respectively. Check a covered empty holder at the study preset. If the build differs by more than 5.5% in any band, use manual capture and revalidate the profile in `dashboard/auto_detect.py` before automatic use. Near-water samples or white 515 nm transmission ≥84% can miss the trigger. Use manual capture for diagnosis. |
| Estimate cancelled or implausible | Check for movement during the three scans. Repeat with a known dilution. Check the model and product identity. Withhold an estimate if the product or concentration falls outside calibration. |
| Missing raw rows or failed save | Exit Demo and use manual capture. Close the CSV in other programs, confirm write access and wait for the scan to finish. Check the raw file for references, complete frames and IDs. |
| Spill or suspected ingress | Stop use, keep the case upright and follow the [spill response](#spill-response) below. |

### Spill response

1. **Stop the measurement and keep the enclosure upright.** Disconnect USB power at a dry, accessible point if safe. If the plug or surrounding equipment is wet, keep clear and ask a laboratory technician to isolate power.
2. **Once power is isolated**, lift the cuvette straight out. For a few drops confined to the pocket, gently blot the floor with a folded lint-free tissue. Remove the tissue completely. Keep it out of the optical openings. Do not pour rinse water into the holder or tilt the case to drain it.
3. **Check where the liquid went.** If liquid reached a side opening, the enclosure interior or a connector, or if the extent is uncertain, leave the device disconnected for technician inspection and cleaning. A dry-looking surface can still carry juice residue.
4. **Before restarting**, confirm the pocket is clean, dry and free of fibres. Resolve any suspected ingress first. Repeat the dark and water checks in [A6](calibration.md) and verify a known dilution before accepting further readings. Discard the interrupted measurement.

See also [Cleveland State University’s laboratory guidance on splashes into electrical equipment](https://www.csuohio.edu/sites/default/files/Chapter%204%20Laboratory%20equipment%20and%20Ficilities.pdf#page=16).

### Verification using archived frames

The archived frame check uses the dashboard's own holder decision for each accepted white frame after dark correction. It supplies the four matching water means at 515, 555, 600 and 640 nm. The code checks for an empty holder within 5.5% of the stored four-count profile, then for water within 6% of the reference in every band. A remaining sample must transmit less than 84% at 515 nm.

In the frame replay, 1,683 of 1,688 juice scans qualified as samples. All five exceptions came from two 10% blackcurrant groups on 11 December. Their transmissions ranged from 85.7% to 90.6%. Both groups had the correct offline type, yet none of their frames would initiate automatic acquisition. Of seven additional water controls, two returned water and five returned uncertain. None would initiate a juice reading. Their 515 nm transmissions reached 108.6%, supporting frequent water checks. These counts describe individual stored frames. They do not test the full insertion sequence or establish a false-trigger rate for future runs.

Run the [13 dashboard tests](reproduce.md) without connecting hardware. They cover message parsing, rejection of saturated counts, reference arithmetic, replay of empty-holder and lid controls, interruption, history writing, display messages and recovery of manual acquisition. The tests use recorded frames, simulated serial traffic and temporary files. They cannot establish whether a new user interprets the result correctly, the display is legible or the housing withstands a spill. To commission the interface, record task completion, errors and elapsed time for unfamiliar operators using coded samples. Check the cap and drip path separately on an unpowered empty enclosure using an absorbent indicator.

[Full manual and numbered sections A1–A9](../docs/manual.md) · [Project home](../README.md)
