# OpenJuice replication manual

**15 December 2026 · RGBW build · protocol 5**

Download the complete repository at the revision cited in the report. Extract it to a new writable folder. All commands start in the folder containing `dashboard` and `firmware`. Keep the original archive intact. See the [operator card](operation.md) or [offline replay](reproduce.md) for a shorter route.

Both LED packages must illuminate the same cuvette without moving between exposures. The display is optional. The CAD gives a starting position for the emitters. The [build record](submission-checklist.md) lists dimensions and costs awaiting confirmation.

## A1. Materials and expenditure

Table A1 reconciles the November 2026 DigiKey UK prices in `docs/bom.md` and the project purchase request. Confirm supplier approval before ordering. A dash means the price is missing. Generic lines require local quotations or stores charges. The last three rows are excluded under section 7.1 of the brief.

**Table A1. Parts for one instrument with display. Prices in GBP exclude VAT and delivery.**

| Item and manufacturer number or specification | Supplier or source | Qty | Unit (£) | Line (£) |
|---|---|---:|---:|---:|
| SparkFun AS7343 Qwiic breakout SEN-23220 | DigiKey UK | 1 | 16.53 | 16.53 |
| SparkFun Qwiic to breadboard cable 17912 | DigiKey UK | 2 | 1.45 | 2.90 |
| Cree white LED C503B-WAN-CBBDB152, Ø5 mm | DigiKey UK | 1 | 0.24 | 0.24 |
| Adafruit 326 SSD1306 OLED, 128 × 64 pixels | DigiKey UK | 1 | 12.88 | 12.88 |
| onsemi 2N3904BU NPN, TO-92 | DigiKey UK | 1 | 0.21 | 0.21 |
| **Priced components fitted by design** | | | | **32.76** |
| Four-lead common-anode RGB LED, Ø10 mm, original unmarked | Unrecorded | 1 | — | — |
| ¼ W resistors, 200 Ω, 2.2 kΩ, 10 kΩ | Generic | 1 each | — | — |
| ¼ W resistors, 400–470 Ω per colour | Generic | 3 | — | — |
| 100 nF ceramic and 10 µF electrolytic, both ≥6.3 V | Generic | 1 each | — | — |
| Solderless breadboard, 83 × 55 mm | Generic | 1 | — | — |
| Jumpers, header pins if needed, insulation and LED restraint | Generic | 1 set | — | — |
| USB data cable with Micro-B device plug | Generic | 1 | — | — |
| Opaque black PLA for four parts and test pieces | Local print stock | 1 build | — | — |
| Thread-forming screws for plastics, sizes in Table A2 | Generic | 16 | — | — |
| Arduino Nano 33 BLE Sense Rev2 | Existing board | 1 | Exempt | Exempt |
| Clear capped cuvette, nominal 10 mm optical path | Laboratory | ≥1 | Exempt | Exempt |
| Water and juice stocks | Test materials | As needed | Exempt | Exempt |

The full £37.33 request also allowed £2.95 for a BOB-12009 converter, £1.17 for three B3F-4055 switches and £0.45 for a spare LED and transistor. The build omits the converter and switches. The £75 cap leaves £37.67 against the full request, before any applicable charges and unpriced lines. Final expenditure and approval are unverified.

Use the [supplier links](bom.md) and record the mass of all prints including supports and failures. Multiply grams by the stores price per kilogram and divide by 1,000. Add the charge and remaining expenses to the request total, counting each purchase once. Compare the final total with £75.

## A2. Drawings, print files and tools

Extract the [print pack](../cad/print-rgbw.zip) into an empty folder and preserve its directory structure.

![Exploded CAD view of cap, lid, display, optics, circuit and base](../cad/OpenJuice_Exploded.png)

**Figure 1.** Exploded assembly. Use Table A2 for sensor screw length.

Open `cad/OpenJuice_Assembly.scad` in OpenSCAD. Set `explosion` to 0 for the assembled view or 1 to separate the parts. The printable design is `cad/enclosure.scad` with `cad/optical_holder.scad` alongside. Select `part`, render and export STL after changes. See the [layout](../cad/enclosure_layout.png) and [PLA schedule](../cad/PLA_assembly.md).

![Section through inlet, sample pocket and receiver](../cad/enclosure_path_section.png)

**Figure A1.** Optical module in section. Light enters the 15 mm bore at left, crosses the vertical cuvette pocket and reaches the sensor board at right. The supplied lid matches the rotated installation in A3. Source drawing from `cad/enclosure_path_section.png`.

Use a filament printer, slicer, opaque PLA, callipers, deburring tool, matching hand drivers, wire cutters, stripper, multimeter with diode mode and, if fitting headers, soldering equipment. Have a computer with a data USB port, a clean pipette or volumetric glassware and lint-free wipes available.

1. Slice in millimetres at 100% scale. First print `pilot_test.stl` and `cuvette_fit.stl` from `cad/enclosure_parts`. Check the 14.8 mm square pocket with the actual cuvette. It must seat fully and withdraw without force. Check screws in the test piece. Increase `pilot_ratio` from 0.88 if the plastic splits or reduce it if the threads slip. Retest after any adjustment.
2. Print `base.stl`, `lid.stl`, `optics.stl` and `cap.stl` from that directory. Place the base floor, lid exterior and optical feet flat on the bed. Clear the bore and blind holes of support material. Inspect for light leaks and record print settings and material mass.
3. Reserve `rgb_insert.stl` and `white_insert.stl` for separate single-source trials. Each occupies the same inlet. The dual-source drawing specifies estimated positions but supplies no dedicated twin fixture.

## A3. Mechanical assembly

> **Photo 2 pending** — LED restraint and sensor alignment with a millimetre scale. Suggested file `docs/photos/02-assembly.jpg`.

Leave USB disconnected. Use the joints in Table A2. Tighten by hand until each part just seats. Avoid loading the OLED glass.

**Table A2. PLA joint schedule. All dimensions in mm. Length includes the countersunk head and excludes pan heads.**

| Joint | Qty | Screw diameter × length | Head and direction | Pilot diameter × depth |
|---|---:|---|---|---|
| Sensor | 4 | 2.5 × 6 | Pan, from rear of board | 2.20 × 9 |
| Optics | 4 | 3 × 8 | 90° countersunk, head ≤6.4 wide, from below | 2.64 × 7 |
| Display | 4 | 2 × 5 | Pan, from inside lid | 1.76 × 4.6 |
| Lid | 4 | 3 × 10 | Pan, from above | 2.64 × 10 |

Figure 1 labels the sensor screws 2.5 × 5 mm. Table A2 follows the assembly CAD and PLA schedule. A 1.6 mm board leaves 4.4 mm engagement with the 6 mm screw and 3.4 mm with the illustrated screw. Verify the fitted length before tightening.

1. Face the AS7343 towards the cuvette. Keep its Qwiic sockets either side of the receiver. Seat the board flush on all four posts and the tunnel rim. Connect the cable and shield the power indicator without covering the detector.
2. Orient the 103 × 123 mm base with USB at left and the breadboard nearest you. Fit the sensor towards USB and the inlet at right. Seat the countersunk heads flush. Check that the pocket centre lies 43 mm from the left and 25 mm from the rear edge.
3. For a repeatable starting geometry, restrain the LEDs externally with an insulating clamp. Aim both into the inlet parallel to the bore. The assembly model puts the RGB centre 3.25 mm below the axis and white 5.75 mm above, with both flange bases 11 mm from the inlet face. Record the actual offsets, immobilise the leads and block ambient light around the pair. These settings require verification with water and a known dilution.
4. Seat the board in its guides with the Nano USB socket facing the 18 × 12 mm opening. Fit the display behind the lid window or blank the window with opaque material. Complete A4 and the initial checks in A5 before closing.
5. Keep wires clear of the optical path, screws and pocket. Fit the lid and check the 19.8 mm locating lip of the small opaque cover in the 20.6 mm opening. Check that insertion leaves the cuvette upright and the cover seated.

## A4. Electrical assembly

> **Photo 3 pending** — Unpowered breadboard showing the rail links, transistor and each series resistor. Suggested file `docs/photos/03-wiring.jpg`.

Wire Figure A2 with power disconnected. Check the [Nano pinout](https://docs.arduino.cc/resources/pinouts/ABX00069-full-pinout.pdf), [SparkFun breakout](https://docs.sparkfun.com/SparkFun_Spectral_Sensor_Breakout_AS7343_Qwiic/hardware_overview/) and [2N3904 package drawing](https://www.onsemi.com/pdf/datasheet/2n3904-d.pdf) against the actual parts.

![Nano, I²C modules, active-low RGB branches and transistor-switched white LED](OpenJuice_Wiring.png)

**Figure A2.** Shared 3.3 V supply, I²C bus and independent illumination circuits. D6 drives the white LED transistor. D9–D11 sink current for red, green and blue respectively. Project drawing from `docs/OpenJuice_Wiring.png` ([vector copy](OpenJuice_Wiring.svg)).

1. Connect Nano 3V3 to the positive rail and GND to the return. Check for split breadboard rails. Leave VUSB disconnected. Connect both modules to the same ground and 3.3 V supply, using VIN on the display. Join SDA to A4 and SCL to A5 on both modules. Keep the sensor's own illuminator off.
2. Fit the 100 nF and 10 µF capacitors in parallel across the rails near the driver, electrolytic positive to 3.3 V. Connect 3.3 V through 200 Ω to the white anode, its cathode to the transistor collector and the emitter to ground. Connect D6 via 2.2 kΩ to the base and 10 kΩ from base to ground. D6 high enables white.
3. Identify the common anode and colours with the meter before connection. Tie the common anode to 3.3 V. Give each cathode its own 400–470 Ω series resistor to its assigned pin. Two 200 Ω resistors in series give 400 Ω. Low enables the colour. Insulate bare leads and verify no short between the rails.

## A5. Firmware, software and verification

1. Install Arduino IDE and Arduino Mbed OS Nano Boards 4.6.0. Install SparkFun AS7343 1.0.0, SparkFun Toolkit 1.2.1, Adafruit GFX 2.0.0 and Adafruit SSD1306 2.5.18 with their dependencies. These are the recorded bench versions.
2. Connect the Nano by USB. Check the rail is approximately 3.3 V. Select **Arduino Nano 33 BLE Sense Rev2** and its port. Upload `firmware/OpenJuice/OpenJuice.ino` and close Serial Monitor. The current sketch and dashboard use protocol 5 for OLED feedback. Use the paired [firmware](../firmware/OpenJuice/OpenJuice.ino) and [dashboard](../dashboard/openjuice.py).
3. Install Python 3.12.4 with Tk. Run these PowerShell commands from the project root. Close the Tk test window before launching the dashboard.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-study.txt
.\.venv\Scripts\python.exe -m tkinter
.\.venv\Scripts\python.exe dashboard/openjuice.py
```

4. Select **Refresh**, the Nano port and **Connect** if automatic connection fails. Check the OLED connection message if fitted. Use a test CSV and the individual illumination settings to check that each source lights alone. Close the enclosure. Select **Sequential RGBW**, **RGB 8x / W 1x**, **55.6 ms** and **Apply**. Check a capture under stable and changing room light. Investigate dark counts before blanking.
5. Confirm that each complete manual RGBW capture has one `capture_id`, four DARK and four final DATA rows plus intermediate PREVIEW rows. Each row contains 18 registers, exposure, light state and timing. Use the raw CSV for analysis. The companion `.scans.csv` summarises sample scans. **Demo** is synthetic.

## A6. Calibration and analysis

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

## A7. Quick guide for the operator

> **Photo 4 pending** — Capped cell showing the fill line and orientation mark beside the holder. Suggested file `docs/photos/04-operation.jpg`.

1. Put the instrument on a dry, level bench. Plug it into the computer and open OpenJuice. Check **Connect**. Start **New CSV**, keep the settings supplied by the engineer and stop **Live**.
2. Fill the clear cell to its line with the supplied pure water away from the instrument. Fit its cap and wipe it dry. Insert it with the mark facing the same way each time. Fit the small light cover. Choose five **Water scans** and press **Set water blank**. Wait for completion.
3. For an immediate estimate, select **Auto detect**. Remove the small cover and cell. Wait for **Empty detected**. Fit a dry, capped sample cell and replace the cover. Keep still through the three-second settling period and three scans until the sound. Read the juice name and estimated percentage on the computer or display. Only use the three calibrated juices. The reading gives no information about freshness or fitness to drink.
4. For a known test, enter the true juice, percentage and preparation ID. Choose **Store result**, including for a wrong prediction. For an unknown, record the display separately and use **Discard** to avoid inventing a true label. Stored tests appear under **Results** and in `openjuice_data/detection_results`. Wait for the empty prompt between samples.
5. To save raw measurements for the report model, stop detection and allow the current exposure to finish. Enter the sample ID, then press **Repeat 10**. Keep the cell still until the sound. **Capture** saves one scan. Automatic estimates use a separate history and do not populate this file. Give the raw CSV to the analyst for A6.
6. Press **Stop**, disconnect, unplug USB and remove the cell. Clean the cell away from the instrument. Keep liquids out of the enclosure. It has no verified liquid seal.

## A8. Troubleshooting

Use Table A3 before accepting a reading. Make wiring changes only with USB disconnected. Repeat the water and known-sample checks after a repair.

**Table A3. Fault isolation and recovery for this build.**

| Symptom | Check and corrective action |
|---|---|
| No PC connection | Use a data cable, close Serial Monitor, refresh the port and reselect the Nano. Check the paired sketch and dashboard. |
| No sensor or blank display | Check 3.3 V, common ground, A4/A5 and cable orientation. An I²C scan should find the sensor at 0x39 and the display at 0x3C or 0x3D. Reload the measurement sketch after a scanner sketch. |
| A colour is absent or swapped | Check common anode, individual resistors and D9–D11 mapping. For white, check D6, LED polarity, transistor pin order and base resistors. Test each source separately. |
| Light warning or non-zero dark | Reseat the cover and sensor. Shield the indicator, OLED and inlet. Check with changing room light. A dark room can hide an open cover because there is no lid switch. |
| Clipping, weak signal or unstable water | Check the preset, reference, seating, beam height, bubbles and fingerprints. Inspect the aperture and LED positions. A gain change requires a new blank and invalidates the study profile. |
| Detector waits indefinitely | Remove the cell until the empty prompt appears. The stored empty profile is 292, 433, 343 and 197 corrected counts at 515, 555, 600 and 640 nm respectively. Check a covered empty holder at the study preset. If the build differs by more than 5.5% in any band, use manual capture and revalidate the profile in `dashboard/auto_detect.py` before automatic use. Near-water samples or white 515 nm transmission ≥84% can miss the trigger. Use manual capture for diagnosis. |
| Estimate cancelled or implausible | Check for movement during the three scans. Repeat with a known dilution. Check the model and product identity. Withhold an estimate if the product or concentration falls outside calibration. |
| Missing raw rows or failed save | Exit Demo and use manual capture. Close the CSV in other programs, confirm write access and wait for the scan to finish. Check the raw file for references, complete frames and IDs. |
| Spill or suspected ingress | Stop use. Isolate USB power from a dry point if safe. Keep the instrument out of service until cleaned, dried and inspected by a technician. |

### Verification using archived frames

The archived frame check uses the dashboard's own holder decision for each accepted white frame after dark correction. It supplies the four matching water means at 515, 555, 600 and 640 nm. The code checks for an empty holder within 5.5% of the stored four-count profile, then for water within 6% of the reference in every band. A remaining sample must transmit less than 84% at 515 nm.

In the frame replay, 1,683 of 1,688 juice scans qualified as samples. All five exceptions came from two 10% blackcurrant groups on 11 December. Their transmissions ranged from 85.7% to 90.6%. Both groups had the correct offline type, yet none of their frames would initiate automatic acquisition. Of seven additional water controls, two returned water and five returned uncertain. None would initiate a juice reading. Their 515 nm transmissions reached 108.6%, supporting frequent water checks. These counts describe individual stored frames. They do not test the full insertion sequence or establish a false-trigger rate for future runs.

Run the [13 dashboard tests](reproduce.md) without connecting hardware. They cover message parsing, rejection of saturated counts, reference arithmetic, replay of empty-holder and lid controls, interruption, history writing, display messages and recovery of manual acquisition. The tests use recorded frames, simulated serial traffic and temporary files. They cannot establish whether a new user interprets the result correctly, the display is legible or the housing withstands a spill. To commission the interface, record task completion, errors and elapsed time for unfamiliar operators using coded samples. Check the cap and drip path separately on an unpowered empty enclosure using an absorbent indicator.

## A9. Licensing and attribution

The project is private. Under `docs/licensing.md`, the proposed terms are CERN-OHL-P-2.0 for original CAD, STL files, circuitry, hardware drawings and hardware documentation, and MIT for firmware, dashboard and software documentation. The full texts are in `LICENSES/CERN-OHL-P-2.0.txt` and `LICENSES/MIT.txt`. Author approval remains outstanding. Inclusion of the texts alone grants no project release. See [licence texts and dependency notices](licensing.md). Confirm rights separately for study code, measurements and photographs before distribution.

Retain copyright and licence notices and the hardware source location on authorised redistribution. The Arduino core, SparkFun libraries, Adafruit libraries and Python dependencies retain their upstream terms. Manufacturer documents retain their owners’ rights. The [IO Rodeo Open Colorimeter](https://github.com/iorodeo/open_colorimeter) is a design reference.
