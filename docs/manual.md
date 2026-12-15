# OpenJuice replication manual

**15 December 2026 · RGBW build · protocol 5**

Download the complete repository at the revision cited in the report. Extract it to a new writable folder. All commands start in the folder containing `dashboard` and `firmware`. Keep the original archive intact. See the [operator card](operation.md) or [offline replay](reproduce.md) for a shorter route.

Both LED packages must illuminate the same cuvette without moving between exposures. The display is optional. The CAD gives a starting position for the emitters. See the [build record](submission-checklist.md) for confirmed settings and remaining checks.


<table>
<tr><td width="54%"><img src="photos/assembly.png" alt="Annotated assembly with fasteners, optical path, breadboard and display"></td><td width="46%"><img src="photos/instrument.jpeg" alt="Assembled OpenJuice showing Scan 1/3 on its OLED"></td></tr>
<tr><td><b>Assembly.</b> The cuvette sits between the two LEDs and the AS7343.</td><td><b>In operation.</b> The sample is covered and the OLED shows the first of three automatic scans.</td></tr>
</table>

## A1. Materials and expenditure

**One instrument with OLED.** Count the parts fitted to one device. The table excludes spare parts, unused purchases and optional test pieces. Prices are November 2026 DigiKey UK unit prices before VAT and delivery, with a separate estimate for filament.

| Component and supplier | Qty | Unit | Amount |
|---|---:|---:|---:|
| [SparkFun SEN-23220 AS7343 breakout](https://www.digikey.co.uk/en/products/detail/sparkfun-electronics/SEN-23220/26769973) | 1 | £16.53 | £16.53 |
| [Adafruit 326 SSD1306 OLED, 128 × 64](https://www.digikey.co.uk/en/products/detail/adafruit-industries-llc/326/5353680) | 1 | £12.88 | £12.88 |
| [Cree C503B-WAN-CBBDB152 white LED, Ø5 mm](https://www.digikey.co.uk/en/products/detail/cree-led/C503B-WAN-CBBDB152/21728379) | 1 | £0.24 | £0.24 |
| [onsemi 2N3904BU NPN, TO-92](https://www.digikey.co.uk/en/products/detail/onsemi/2N3904BU/1413) for white LED | 1 | £0.21 | £0.21 |
| **Priced electronics** | | | **£29.86** |
| Black PLA, four parts at solid volume | 0.1937 kg | £26.99/kg | £5.23 |
| **Estimated subtotal** | | | **£35.09** |

This leaves **£39.91** of the £75 allowance before wiring, unpriced items and charges. Count only fitted leads. Where a [SparkFun 17912 Qwiic cable](https://www.digikey.co.uk/en/products/detail/sparkfun-electronics/17912/13998112) is used, add £1.45 per cable. The photograph confirms jumper wiring but does not identify the cable part numbers. With two purchased cables the subtotal would be £37.99.

### Other items needed

| Item | Quantity and source |
|---|---|
| RGB LED, Ø10 mm, four leads, common anode | 1 obtained from existing stock, no purchase cost. Manufacturer unknown. |
| ¼ W resistors | 1 each of 200 Ω, 2.2 kΩ and 10 kΩ, plus 3 × 400–470 Ω, one per colour. Generic electronics stock. |
| Supply capacitors | 1 × 100 nF ceramic and 1 × 10 µF electrolytic, both ≥6.3 V. Generic stock. |
| Connections | 1 half-size 83 × 55 mm breadboard, DuPont jumpers, insulating tape, headers if needed and 1 Micro-B USB data cable. Check local stores prices. |
| Self-tapping screws for plastic | 4 each of M2.5 × 5, M3 × 8 countersunk, M2 × 5 and M3 × 10 mm. See [joint schedule](../cad/PLA_assembly.md). |
| Existing controller | 1 Arduino Nano 33 BLE Sense Rev2, exempt under section 7.1 |
| Laboratory supplies | Rectangular 4.5 mL cuvette with cover, pure water and stocks of blackcurrant, orange and pineapple. Cuvettes and test samples are exempt. |

For a replacement, [NTE Electronics NTE30158](https://datasheet.lcsc.com/datasheet/pdf/f47720ec44a5883460e0e3e49fbd32f8.pdf) is a 10 mm diffused common-anode RGB LED with four pins. Verify the pin order, fit and output at the project drive settings. Repeat water and known-dilution checks before transferring any calibration. Obtain new parts through an approved supplier.

### Estimating print cost

The base, lid, optics and cap enclose 96.691, 33.634, 20.460 and 5.427 cm³ respectively, calculated from the closed STL meshes. At [1.24 g/cm³](https://www.filamentive.com/wp-content/uploads/2025/04/rPLA-TDS.pdf), 156.212 cm³ of solid PLA weighs about **194 g**. At [£26.99 per kg](https://www.filamentive.com/product/pla-black-3d-printer-filament/?attribute_weight=1KG), that gives **£5.23**. This is a solid-material estimate. Infill reduces the part mass, while supports, purge and failed prints add consumption. For a specific print, multiply total slicer grams by the local price per kg and divide by 1,000.

## A2. Drawings, print files and tools

Extract the [print pack](../cad/print-rgbw.zip) into an empty folder and preserve its directory structure.

![Exploded CAD view of cap, lid, display, optics, circuit and base](../docs/photos/assembly.png)

**Figure 1.** Annotated assembly. Green arrows show where parts fit. Orange lines indicate connections. Use A4 for the electrical pin assignments.

Open `cad/OpenJuice_Assembly.scad` in OpenSCAD. Set `explosion` to 0 for the assembled view or 1 to separate the parts. The printable design is `cad/enclosure.scad` with `cad/optical_holder.scad` alongside. Select `part`, render and export STL after changes. See the [layout](../cad/enclosure_layout.png) and [PLA schedule](../cad/PLA_assembly.md).

![Section through inlet, sample pocket and receiver](../cad/enclosure_path_section.png)

**Figure A1.** Optical module in section. Light enters the 15 mm bore at left, crosses the vertical cuvette pocket and reaches the sensor board at right. The supplied lid matches the rotated installation in A3. Source drawing from `cad/enclosure_path_section.png`.

Use a filament printer, slicer, opaque PLA, callipers, deburring tool, matching hand drivers, wire cutters, stripper, multimeter with diode mode and, if fitting headers, soldering equipment. Have a computer with a data USB port, a clean pipette or volumetric glassware and lint-free wipes available.

### Printer and plate layout

The prototype used a **Bambu Lab P2S, 0.4 mm nozzle and default slicer settings**. Choose opaque black PLA to limit light leakage and internal reflections. Opaque black PLA+ or PETG are alternatives to test with the matching material profile. Check fit and dark readings again after a material change.

The largest footprint is 103 × 123 mm, small enough for many desktop FDM printers. Auto-arrange the four parts on the P2S plate at full scale. For an A1 mini, start with the base and cap on one plate and the lid and optics on a second. Check [build area](https://www.print3dd.com/wp-content/uploads/2025/12/Brochure_Bambu-Lab_2025_compressed.pdf), brim and clearance in the slicer. Use an extra plate if needed. Scaling the parts would change the screw and cuvette fits.

### Print and check

1. Slice in millimetres at 100% scale. First print `pilot_test.stl` and `cuvette_fit.stl` from `cad/enclosure_parts`. Check the 14.8 mm square pocket with the actual cuvette. It must seat fully and withdraw without force. Check screws in the test piece. Increase `pilot_ratio` from 0.88 if the plastic splits or reduce it if the threads slip. Retest after any adjustment.
2. Print `base.stl`, `lid.stl`, `optics.stl` and `cap.stl` from that directory. Place the base floor, lid exterior and optical feet flat on the bed. Clear the bore and blind holes of support material. Inspect for light leaks and record print settings and material mass.
3. Reserve `rgb_insert.stl` and `white_insert.stl` for separate single-source trials. Each occupies the same inlet. The dual-source drawing specifies estimated positions but supplies no dedicated twin fixture.

## A3. Mechanical assembly

<img src="../docs/photos/interior.jpeg" alt="Open enclosure with half-size breadboard, optical block and taped leads to the lid" width="650">

**Inside the prototype.** The lid and OLED lead are on the left. The Nano is on the half-size breadboard in the centre. The optical module on the right holds the AS7343 at one end and the LEDs at the other. Insulating tape secures the DuPont leads and shields the rear of the emitters to reduce stray light.

Leave USB disconnected. Use the joints in Table A2. Tighten by hand until each part just seats. Avoid loading the OLED glass.

**Table A2. PLA joint schedule. All dimensions in mm. Length includes the countersunk head and excludes pan heads.**

| Joint | Qty | Screw diameter × length | Head and direction | Pilot diameter × depth |
|---|---:|---|---|---|
| Sensor | 4 | M2.5 × 5 | Pan, from rear of board | 2.20 × 9 |
| Optics | 4 | M3 × 8 | 90° countersunk, head ≤6.4 wide, from below | 2.64 × 7 |
| Display | 4 | M2 × 5 | Pan, from inside lid | 1.76 × 4.6 |
| Lid | 4 | M3 × 10 | Pan, from above | 2.64 × 10 |

The M labels follow the drawing and give nominal diameters. Use self-tapping screws directly in the PLA pilots. A 5 mm screw through a 1.6 mm sensor board gives about 3.4 mm engagement. This design suits infrequent opening. For frequent servicing, redesign the bosses and holes to the chosen heat-set insert dimensions and use matching machine screws.

1. Face the AS7343 towards the cuvette. Keep its Qwiic sockets either side of the receiver. Seat the board flush on all four posts and the tunnel rim. Connect the cable and shield the power indicator without covering the detector.
2. Orient the 103 × 123 mm base with USB at left and the breadboard nearest you. Fit the sensor towards USB and the inlet at right. Seat the countersunk heads flush. Check that the pocket centre lies 43 mm from the left and 25 mm from the rear edge.
3. Secure both LED bodies at the inlet. Insulate exposed leads separately, then tape over the backs without obstructing either lens. Aim both into the inlet parallel to the bore. The assembly model puts the RGB centre 3.25 mm below the axis and white 5.75 mm above, with both flange bases 11 mm from the inlet face. Record the actual offsets, immobilise the leads and block ambient light around the pair. These settings require verification with water and a known dilution.
4. Seat the half-size breadboard in its guides with the Nano USB socket facing the 18 × 12 mm opening. Test the USB plug with the Nano at the board edge. Secure the DuPont bundles with insulating tape and leave slack for lifting the lid. Fit the display behind the lid window or blank the window with opaque material. Complete A4 and the initial checks in A5 before closing.
5. Keep wires clear of the optical path, screws and pocket. Fit the lid and check the 19.8 mm locating lip of the small opaque cover in the 20.6 mm opening. Check that insertion leaves the cuvette upright and the cover seated.

**Board compatibility.** The guides accept an 83 × 55 mm breadboard. A full-size breadboard will not fit. An Uno may fit the available space with a different mounting arrangement. Check socket position, lid clearance, logic voltage, pin assignments and firmware support before substituting another board. The documented configuration uses the Nano.

## A4. Electrical assembly

See the [open enclosure photograph](photos/interior.jpeg) for cable routing. Use the diagram below for continuity checks before applying power.

Wire Figure A2 with power disconnected. Check the [Nano pinout](https://docs.arduino.cc/resources/pinouts/ABX00069-full-pinout.pdf), [SparkFun breakout](https://docs.sparkfun.com/SparkFun_Spectral_Sensor_Breakout_AS7343_Qwiic/hardware_overview/) and [2N3904 package drawing](https://www.onsemi.com/pdf/datasheet/2n3904-d.pdf) against the actual parts.

![Nano, I²C modules, active-low RGB branches and transistor-switched white LED](OpenJuice_Wiring.png)

**Figure A2.** Shared 3.3 V supply, I²C bus and independent illumination circuits. D6 drives the white LED transistor. D9–D11 sink current for red, green and blue respectively. Project drawing from `docs/OpenJuice_Wiring.png` ([vector copy](OpenJuice_Wiring.svg)).

1. Connect Nano 3V3 to the positive rail and GND to the return. Check for split breadboard rails. Leave VUSB disconnected. Connect both modules to the same ground and 3.3 V supply, using VIN on the display. Join SDA to A4 and SCL to A5 on both modules. Keep the sensor's own illuminator off.
2. Fit the 100 nF and 10 µF capacitors in parallel across the rails near the driver, electrolytic positive to 3.3 V. Connect 3.3 V through 200 Ω to the white anode, its cathode to the transistor collector and the emitter to ground. Connect D6 via 2.2 kΩ to the base and 10 kΩ from base to ground. D6 high enables white.
3. Identify the common anode and colours with the meter before connection. Tie the common anode to 3.3 V. Give each cathode its own 400–470 Ω series resistor to its assigned pin. Two 200 Ω resistors in series give 400 Ω. Low enables the colour. Insulate bare leads and verify no short between the rails.

## A5. Firmware, software and verification

### What you need

- **For daily operation** use a computer with a graphical desktop, a free USB data port, serial access and a writable folder for CSV files. The Nano runs the uploaded sketch. The PC runs acquisition and prediction. The OLED is optional.
- **For setup** use Arduino IDE, a USB data cable and the complete project folder. Install Python 3.12.4 with Tk, pip and venv. The [pinned requirements](../requirements-study.txt) include pySerial for USB communication, Matplotlib and NumPy for display and processing, and pandas, SciPy, scikit-learn and joblib for analysis.
- **For offline verification** use the [study archive and replay guide](../docs/reproduce.md). This route needs no instrument.

### Upload and connect

1. Install Arduino IDE and Arduino Mbed OS Nano Boards 4.6.0. Install SparkFun AS7343 1.0.0, SparkFun Toolkit 1.2.1, Adafruit GFX 2.0.0 and Adafruit SSD1306 2.5.18 with their dependencies. These are the recorded bench versions.
2. Connect the Nano by USB. Check the rail is approximately 3.3 V. Select **Arduino Nano 33 BLE Sense Rev2** and its port. Upload `firmware/OpenJuice/OpenJuice.ino` and close Serial Monitor. The current sketch and dashboard use protocol 5 for OLED feedback. Use the paired [firmware](../firmware/OpenJuice/OpenJuice.ino) and [dashboard](../dashboard/openjuice.py).
3. Install Python 3.12.4 with Tk. Run these PowerShell commands from the project root. Close the Tk test window before launching the dashboard.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-study.txt
.\.venv\Scripts\python.exe -m tkinter
.\.venv\Scripts\python.exe dashboard/openjuice.py
```

### Check the first recording

1. Select **Refresh**, the Nano port and **Connect** if automatic connection fails. Check the OLED connection message if fitted. Use a test CSV and the individual illumination settings to check that each source lights alone. Close the enclosure. Select **Sequential RGBW**, **RGB 8x / W 1x**, **55.6 ms** and **Apply**. Check a capture under stable and changing room light. Investigate dark counts before blanking.
2. Confirm that each complete manual RGBW capture has one `capture_id`, four DARK and four final DATA rows plus intermediate PREVIEW rows. Each row contains 18 registers, exposure, light state and timing. Use the raw CSV for analysis. The companion `.scans.csv` summarises sample scans. **Demo** is synthetic.

## A6. Calibration and analysis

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

## A7. Quick guide for the operator

<img src="photos/blackcurrant.jpeg" width="520" alt="White light illuminating blackcurrant juice with the small cover removed">

*The cover was removed to show white light passing through the blackcurrant sample. Replace it before taking any measurement. Discard readings made with the cover off.*

**Before starting**, use the computer configured in A5. Never pour liquid into the enclosure. A 30% result means 30 mL of stock per 100 mL of final mixture.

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
