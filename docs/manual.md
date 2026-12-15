# OpenJuice Spectrophotometer replication manual

**V5 · RGBW build · protocol 5**

Download the complete repository at this revision for the RGBW build. The report QR points to the earlier study files. For those files use the [offline guide](reproduce.md). Extract it to a new writable folder. All commands start in the folder containing `dashboard` and `firmware`. Keep the original archive intact. See the [operator card](operation.md) or [offline replay](reproduce.md) for a shorter route.

Both LED packages must illuminate the same cuvette without moving between exposures. The display is optional. The CAD gives a starting position for the emitters. See the [build record](submission-checklist.md) for confirmed settings and remaining checks.


<table>
<tr><td width="54%"><img src="photos/assembly.png" alt="Annotated assembly with fasteners, optical path, breadboard and display"></td><td width="46%"><img src="photos/instrument.jpeg" alt="Assembled OpenJuice Spectrophotometer showing Scan 1/3 on its OLED"></td></tr>
<tr><td><b>Assembly.</b> The cuvette sits between the two LEDs and the AS7343. <a href="bom.md">Bill of materials</a></td><td><b>In operation.</b> The sample is covered and the OLED shows the first of three automatic scans.</td></tr>
</table>

## A1. Materials and expenditure

**One OpenJuice Spectrophotometer with OLED.** Estimated cost against the £75 allowance is **£41.43**, leaving **£33.57**. Replacing the existing Nano adds £29.30, giving a total of **£70.73**. The existing controller, test samples and cuvettes are exempt under coursework §7.1.

The first four prices come from the 18 November 2026 DigiKey UK request. Other parts use UK catalogue rates checked on 15 December 2026, allocated to quantities consumed. Filament uses the saved slicer rate. Prices exclude delivery and additional VAT. Buying whole packs can cost more.

| Component and supplier | Qty | Unit | Amount |
|---|---:|---:|---:|
| [SparkFun SEN-23220 AS7343 breakout](https://www.digikey.co.uk/en/products/detail/sparkfun-electronics/SEN-23220/26769973) | 1 | £16.53 | £16.53 |
| [Adafruit 326 SSD1306 OLED, 128 × 64](https://www.digikey.co.uk/en/products/detail/adafruit-industries-llc/326/5353680) | 1 | £12.88 | £12.88 |
| [Cree C503B-WAN-CBBDB152 white LED, Ø5 mm](https://www.digikey.co.uk/en/products/detail/cree-led/C503B-WAN-CBBDB152/21728379) | 1 | £0.24 | £0.24 |
| [onsemi 2N3904BU NPN, TO-92](https://www.digikey.co.uk/en/products/detail/onsemi/2N3904BU/1413) for white LED | 1 | £0.21 | £0.21 |
| **Priced electronics** | | | **£29.86** |
| Black PLA, complete P2S plate | 147.73 g | £24.99/kg | £3.69 |
| **Key electronics and printing** | | | **£33.55** |
| 10 mm common-anode RGB LED, [Adafruit 848 price comparison](https://www.digikey.co.uk/en/products/detail/adafruit-industries-llc/848/9770532) | 1 | £7.43/10 | £0.74 |
| 0.25 W resistors, [200 Ω](https://uk.farnell.com/yageo/mfr-25fte52-200r/res-200r-0-25w-axial-metal-film/dp/3952700) and [other values](https://kitronik.co.uk/products/resistor-pack-of-100) | 6 | mixed | £0.09 |
| [100 nF ceramic capacitor](https://kitronik.co.uk/products/3101-100n-capacitor-ceramic-50v-100nf-pack-of-50) | 1 | £1.85/50 | £0.04 |
| [10 µF electrolytic capacitor](https://kitronik.co.uk/products/3102-10u-capacitor-electrolytic-16v-10uf-pack-of-25) | 1 | £0.75/25 | £0.03 |
| [400-point breadboard, 83 × 55 mm](https://uk.farnell.com/c/tools-production-supplies/prototyping-tools-breadboards/solderless-breadboards?total-number-of-tie-points=400tie-points) | 1 | £2.21 | £2.21 |
| [DuPont jumper conductors](https://uk.farnell.com/pro-signal/psg-jrbn40-mf/jumper-ribbon-cable-m-f-dev-eval/dp/2452752) | 16 | £5.20/40 | £2.08 |
| [2.54 mm module header pins](https://kitronik.co.uk/products/4133-straight-single-row-pcb-pin-headers-254mm-36-way) | 10 | £0.27/36 | £0.08 |
| [Insulating tape](https://uk.farnell.com/c/tools-production-supplies/tape/electrical-insulating-tape?brand=tesa&product-range=tesaflex-53948) | 0.50 m | £2.05/25 m | £0.04 |
| [Micro-B USB data lead](https://kitronik.co.uk/products/4154-1m-usb-type-a-to-micro-b-usb-noodle-cable) | 1 | £1.50 | £1.50 |
| [Self-tapping screws, four sizes](https://www.pts-uk.com/products/screws-for-plastics/pozi-pan-polyfix45) | 16 | mixed | £1.07 |
| **Other stock excluding controller** | | | **£7.88** |
| **Estimated cost against allowance** | | | **£41.43** |
| [Arduino Nano 33 BLE Sense Rev2](https://enrgtech.co.uk/product/evaluation-boards-embedded-mcu-dsp/ET23885109/ABX00070) | 1 | £29.30 | £29.30 |
| **Total including controller** | | | **£70.73** |

The RGB LED was unmarked. The white LED and transistor part numbers refer to the order. Check the installed parts when rebuilding. The estimate uses 470 Ω per colour. Use the [assembly schedule](../cad/PLA_assembly.md) for screw lengths and heads. The short and countersunk screw prices use comparable catalogue sizes.

### Selection and laboratory supplies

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

### Print cost from the saved plate

[Download the Bambu Studio P2S print file (.gcode.3mf)](../cad/OpenJuice_p2s.gcode.3mf)

Bambu Studio estimates **147.73 g of black PLA** (48.75 m) and **3 h 52 min** for one plate. At the saved rate, 0.14773 kg × £24.99/kg gives **£3.69** for filament. This excludes electricity, labour and failed prints. The estimate covers the base, lid, optical block, cap, both optional LED inserts and supports. The RGBW assembly leaves the single-source inserts out. Removing them changes the estimate.

Open the saved plate in Bambu Studio to inspect its toolpaths. It targets a **Bambu Lab P2S with a 0.4 mm nozzle**, 0.20 mm layers, two wall loops, 15% sparse infill and automatic tree supports.

**Before printing**, review slicer warning `1000C001` in the saved plate. It flags a bed temperature above the filament profile setting. Use this plate for cost and toolpath reference. Check the actual printer, nozzle, plate and filament profiles, resolve the warning and re-slice the STLs before printing.

## A2. Drawings, print files and tools

Extract the [print pack](../cad/print-rgbw.zip) into an empty folder and preserve its directory structure.

![Exploded CAD view of cap, lid, display, optics, circuit and base](../docs/photos/assembly.png)

**Figure 1.** Annotated assembly. Green arrows show where parts fit. Orange lines indicate connections. Use the [wiring guide](../docs/wiring.md) for the electrical pin assignments.

Open [`cad/OpenJuice_Assembly.scad`](../cad/OpenJuice_Assembly.scad) in OpenSCAD. Set `explosion` to 0 for the assembled view or 1 to separate the parts. The printable design is [`cad/enclosure.scad`](../cad/enclosure.scad) with [`cad/optical_holder.scad`](../cad/optical_holder.scad) alongside. Select `part`, render and export STL after changes. See the [layout](../cad/enclosure_layout.png) and [PLA schedule](../cad/PLA_assembly.md).

![Section through inlet, sample pocket and receiver](../cad/enclosure_path_section.png)

**Figure A1.** [Optical section](../cad/enclosure_path_section.png) (report Fig. B.3, CERN-OHL-P-2.0). The inlet is at left in this view. The arrows show successive exposures through the 15 mm bore, centred 25 mm above the seat. LED heights are illustrative. For mounting, follow the [assembly model and instructions](../docs/assembly.md), with the RGB centre below the axis and white above.

Use a filament printer, slicer, opaque PLA, callipers, deburring tool, matching hand drivers, wire cutters, stripper, multimeter with diode mode and, if fitting headers, soldering equipment. Have a computer with a data USB port, a pipette capable of 0.1 mL increments or a small graduated syringe and lint-free wipes available.

### Printer and plate layout

The prototype used a **Bambu Lab P2S with a 0.4 mm nozzle**. See the [saved plate](../cad/OpenJuice_p2s.gcode.3mf) for the slicer settings. Choose opaque black PLA to limit light leakage and internal reflections. Opaque black PLA+ or PETG are alternatives to test with the matching material profile. Check fit and dark readings again after a material change.

The largest footprint is 103 × 123 mm, small enough for many desktop FDM printers. Auto-arrange the four parts on the P2S plate at full scale. For an A1 mini, start with the base and cap on one plate and the lid and optics on a second. Check [build area](https://www.print3dd.com/wp-content/uploads/2025/12/Brochure_Bambu-Lab_2025_compressed.pdf), brim and clearance in the slicer. Use an extra plate if needed. Scaling the parts would change the screw and cuvette fits.

### Print and check

1. Slice in millimetres at 100% scale. First print `pilot_test.stl` and `cuvette_fit.stl` from `cad/enclosure_parts`. Check the 14.8 mm square pocket with the actual cuvette. It must seat fully and withdraw without force. Check screws in the test piece. Increase `pilot_ratio` from 0.88 if the plastic splits or reduce it if the threads slip. Retest after any adjustment.
2. Print `base.stl`, `lid.stl`, `optics.stl` and `cap.stl` from that directory. Place the base floor, lid exterior and optical feet flat on the bed. Clear the bore and blind holes of support material. Inspect for light leaks and record print settings and material mass.
3. Reserve `rgb_insert.stl` and `white_insert.stl` for separate single-source trials. Each occupies the same inlet. The dual-source drawing specifies estimated positions but supplies no dedicated twin fixture.

## A3. Mechanical assembly

<img src="photos/interior.png" alt="Labelled prototype with OLED lid at left, Nano and breadboard in the centre, and sensor, cuvette holder and LEDs at right" width="650">

**[Inside the prototype](photos/interior.png) (report Fig. B.4, CC BY 4.0).** USB is at the top of this photograph. The lid and OLED lead are on the left. The Nano is on the half-size breadboard in the centre. The optical module on the right holds the AS7343 at one end and the LEDs at the other. Insulating tape secures the DuPont leads and shields the rear of the emitters to reduce stray light.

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
3. Secure both LED bodies at the inlet. Insulate exposed leads separately, then tape over the backs without obstructing either lens. Aim both into the inlet parallel to the bore. The [optical section](../cad/enclosure_path_section.png) illustrates exposures only. The [assembly model](../cad/OpenJuice_Assembly.scad) puts the RGB centre 3.25 mm below the axis and white 5.75 mm above, with both flange bases 11 mm from the inlet face. Record the actual offsets, immobilise the leads and block ambient light around the pair. These settings require verification with water and a known dilution.
4. Seat the half-size breadboard in its guides with the Nano USB socket facing the 18 × 12 mm opening. Test the USB plug with the Nano at the board edge. Secure the DuPont bundles with insulating tape and leave slack for lifting the lid. Fit the display behind the lid window or blank the window with opaque material. Complete A4 and the initial checks in A5 before closing.
5. Keep wires clear of the optical path, screws and pocket. Fit the lid and check the 19.8 mm locating lip of the small opaque cover in the 20.6 mm opening. Check that insertion leaves the cuvette upright and the cover seated.

**Board compatibility.** The guides accept an 83 × 55 mm breadboard. A full-size breadboard will not fit. An Uno may fit the available space with a different mounting arrangement. Check socket position, lid clearance, logic voltage, pin assignments and firmware support before substituting another board. The documented configuration uses the Nano.

### Spill prevention and holder design

**Leave room for movement.** Prepare **4.0 mL in a 4.5 mL cuvette** away from the instrument. The remaining 0.5 mL of headspace reduces the chance of liquid crossing the rim during handling. Cap the cell and wipe the outside dry before insertion.

**Check the grip before filling.** The nominal seat-to-lid height is 44.8 mm. A 45 mm cell body would project only 0.2 mm. With an empty capped cell, check clearance under the cover and practise lifting it straight out by the sides above the windows. If grip is insufficient, choose a taller compatible cell and recheck seating, cover clearance, alignment and calibration.

**Keep small drips below the optics.** The [section drawing](../cad/enclosure_path_section.png) shows the LED and sensor facing each other across the raised optical path. The 15 mm bore is centred 25 mm above the solid PLA seat, so its lower edge is **17.5 mm above the floor**. Small drips can collect in the recessed pocket below the openings while the instrument stays upright.

The [PLA holder](../cad/enclosure.scad) has its own closed floor and screws to the enclosure base. No liquid seal has been verified. After any spill, follow the [spill response](troubleshooting.md#spill-response) before reuse.

## A4. Electrical assembly

Use the [labelled photograph](photos/interior.png) to locate the components and the [original photograph](photos/interior.jpeg) to trace the cables. Use the diagram below for continuity checks before applying power.

Wire Figure A2 with power disconnected. Check the [Nano pinout](https://docs.arduino.cc/resources/pinouts/ABX00069-full-pinout.pdf), [SparkFun breakout](https://docs.sparkfun.com/SparkFun_Spectral_Sensor_Breakout_AS7343_Qwiic/hardware_overview/) and [2N3904 package drawing](https://www.onsemi.com/pdf/datasheet/2n3904-d.pdf) against the actual parts.

![Nano, I²C modules, active-low RGB branches and transistor-switched white LED](OpenJuice_Wiring.png)

**Figure A2.** Shared 3.3 V supply, I²C bus and independent illumination circuits. D6 drives the white LED transistor. D9–D11 sink current for red, green and blue respectively. [Editable SVG](OpenJuice_Wiring.svg) · [Full-size PNG](OpenJuice_Wiring.png) · [CERN-OHL-P-2.0](licensing.md).

1. Connect Nano 3V3 to the positive rail and GND to the return. Check for split breadboard rails. Leave VUSB disconnected. Connect both modules to the same ground and 3.3 V supply, using VIN on the display. Join SDA to A4 and SCL to A5 on both modules. Keep the sensor's own illuminator off.
2. Fit the 100 nF and 10 µF capacitors in parallel across the rails near the driver, electrolytic positive to 3.3 V. Connect 3.3 V through 200 Ω to the white anode, its cathode to the transistor collector and the emitter to ground. Connect D6 via 2.2 kΩ to the base and 10 kΩ from base to ground. D6 high enables white.
3. Identify the common anode and colours with the meter before connection. Tie the common anode to 3.3 V. Give each cathode its own 400–470 Ω series resistor to its assigned pin. Two 200 Ω resistors in series give 400 Ω. Low enables the colour. Insulate bare leads and verify no short between the rails.

## A5. Firmware, software and verification

### What you need

- **For daily operation** use a computer with a graphical desktop, a free USB data port, serial access and a writable folder for CSV files. The Nano runs the uploaded sketch. The PC runs acquisition and prediction. The OLED is optional.
- **For setup** use Arduino IDE, a USB data cable and the complete project folder. Install Python 3.12.4 with Tk, pip and venv. The [pinned requirements](../requirements-study.txt) include pySerial for USB communication, Matplotlib and NumPy for display and processing, and pandas, SciPy, scikit-learn and joblib for analysis.
- **For offline verification** use the [study archive and replay guide](../docs/reproduce.md). This route needs no instrument.

### Upload and connect

1. Install Arduino IDE and Arduino Mbed OS Nano Boards 4.6.0. Install SparkFun AS7343 1.0.0, SparkFun Toolkit 1.2.1, Adafruit BusIO 1.17.4, Adafruit GFX 2.0.0 and Adafruit SSD1306 2.5.18 with their dependencies. These are the recorded bench versions.
2. Connect the Nano by USB. Check the rail is approximately 3.3 V. For the Sense Rev2, select **Arduino Nano 33 BLE** (`arduino:mbed_nano:nano33ble`) and its port. Upload `firmware/OpenJuice/OpenJuice.ino` and close Serial Monitor. The current sketch and dashboard use protocol 5 for OLED feedback. Use the paired [firmware](../firmware/OpenJuice/OpenJuice.ino) and [dashboard](../dashboard/openjuice.py).
3. Install Python 3.12.4 with Tk. Run these PowerShell commands from the project root. Close the Tk test window before launching the dashboard.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-study.txt
.\.venv\Scripts\python.exe -m tkinter
.\.venv\Scripts\python.exe dashboard/openjuice.py
```

To check compilation without a device, run `arduino-cli compile --clean --fqbn arduino:mbed_nano:nano33ble firmware/OpenJuice` from the repository root with the same core and libraries installed.

### Check the first recording

1. Select **Refresh**, the Nano port and **Connect** if automatic connection fails. Start a test file with **New CSV**. Choose fixed **1x** gain and **Apply**, then check each source separately. Close the enclosure and inspect dark counts under stable and changing room light. Restore **Sequential RGBW**, **RGB 8x / W 1x**, **55.6 ms** and **Apply**. Start a fresh file and [record a water blank](../docs/calibration.md) before using **Capture**. The study preset requires matching references.
2. Confirm that each complete manual RGBW capture has one `capture_id`, four DARK and four final DATA rows plus intermediate PREVIEW rows. Each row contains 18 registers, exposure, light state and timing. Use the raw CSV for analysis. The companion `.scans.csv` summarises sample scans. **Demo** is synthetic.

### Acquisition panel

![OpenJuice Spectrophotometer acquisition tab showing the connection controls, four spectral plots and channel quality table](../docs/photos/acquisition.png)

*Figure A3. Acquisition before connection. COM4 is an example. Maximise the window to see the illumination, plot and export controls at the right.*

For a first measurement, connect the instrument, apply the study settings, start a new file and take the water blank described in [A6](../docs/calibration.md). Wait for **Blanks: 4/4** before measuring the sample. The four plots show the response under each light source. The horizontal axis gives the sensor band centre in nanometres.

| Control | How to use it |
|---|---|
| **Serial port**, **Refresh**, **Connect**, **Disconnect** | Refresh the list after plugging in the Nano. Select its port, connect and check the status at the top right. Disconnect after the last scan to release the port. |
| **Demo** | Explore simulated scans without hardware. Demo readings do not enter the raw log. |
| **Gain**, **Integration**, **Apply** | Gain amplifies the detector signal. Integration sets the exposure duration. Use **RGB 8x / W 1x** and **55.6 ms** for the study. Auto or fixed gains are available for diagnostics. Apply clears the reference, so take another blank. |
| **Illumination** | Select a single LED for alignment, Sequential RGB for three colours or **Sequential RGBW** for the study. |
| **Sample ID**, **New CSV** | Choose an unused file name to start the session. Give each preparation a unique ID before recording. The footer tracks the file, blanks and captures. |
| **Water scans**, **Set water blank** | Choose at least five repeats, insert DI water, fit the cover and start the reference series. A separate mean is stored for each source. |
| **Capture**, **Repeat 10**, **Repeat 50** | Record one complete scan or a batch under the same ID. Keep the cell still. Repeated scans measure repeatability within a preparation. |
| **Live**, **Stop** | Live keeps acquiring and logging sample scans. Use a test CSV for alignment. Stop ends live or automatic operation and lets the current repeat scan finish. |
| **Plot selector**, **Save figure** | Raw counts shows the illuminated reading. Dark corrected subtracts background. Sample + water overlays the signals. Sample − water plots their difference. Transmittance (%) and Absorbance use the reference. Stop acquisition and save the complete plot for a record. |
| **Auto detect**, **Stop detection** | Activate the empty-holder check and three-scan estimate. Manual CSV logging pauses. Stop detection to resume manual recording. |
| **Choose model**, **Results** | Select a compatible dashboard JSON model while idle. Results opens the saved prediction history. In the review dialog, **Store result** saves a labelled test and **Discard** skips it. **Close** dismisses the history. |

Read **Light** and **nm** together to identify a channel. **Dark** and **On** are counts with the LED off and on. **SAT** flags either reading at or above 98% of full scale. **LOW** flags fewer than 10 net counts. **OK** clears those two checks only. Use A6 to assess the blank and drift.

### Analysis panel

![Analysis tab showing a held-out day, training and validation rows, confusion matrices and estimates](../docs/photos/analysis.png)

*Figure A4. Model workbench with 12 December held out. This example has 86 training and 59 validation spectra. The separate offline study uses 138 groups across three held-out days.*

Analysis works on saved measurements without a serial connection. To explore the project data, [extract the archived inputs](../docs/reproduce.md) in a clean working copy first. In **Model workbench**, work from the recording controls on the left to the fit and export controls on the right.

1. **Load and check recordings.** **Reload recordings** reads the known files, clears manually imported rows and reapplies the split preset. **Import raw CSV** adds a dashboard recording. Give recordings from the same material the same group name. **Capture audit** lists scan decisions and file errors. Use **Save audit CSV** to retain them.
2. **Choose the split.** Select a held-out date or the 30%, 60% and 90% levels and press **Apply split**. **Clear assignments** followed by **Apply split** resets the selection. Use **Filter** to find rows. Select rows and press **Training**, **Validation** or **Ignore** to assign their groups. Keep all repeats of a preparation together.
3. **Fit and test.** Choose **Auto tune** to compare models using training folds, or select **Two-stage white**, **White ridge** or **RGBW ridge** for a fixed method. Include at least two concentrations per drink in training. Press **Train and validate** to score the reserved groups.
4. **Read the plots.** Choose **Absorbance** or **Transmittance** to inspect spectra. **Validation results** shows actual classes in rows and predictions in columns. Diagonal counts are correct. The scatter plot compares prepared and estimated percentages. Points near the dashed line have small errors.
5. **Export.** **Save plot** writes a PNG or PDF. **Save CSV** exports predictions in the validation view after training, otherwise prepared rows with their split assignments. **Save model** exports fitted dashboard parameters as JSON for **Choose model**.

**Lab comparison.** Select the drink and source/band, then use **Reload comparison** to refresh the paired 12 December data. **Save paired CSV** exports matched readings and **Save plot** exports the figure. Reference absorbance at or above 3 is visible but excluded from transfer fitting.

**Grouped validation.** Use **Rebuild from raw** in a separate copy because it rewrites validation files. **Day** holds out a recording date. **Dec12** holds out one dilution across all three drinks and both preparations. Select a model and view to inspect matrices, predictions, errors, folds, controls or preparation records. In **By juice**, choose the drink and compare **Known juice** with **Automatic** routing. **Save CSV** exports the current table.

## A6. Calibration and analysis

Start with a connected instrument and a clean **4.5 mL rectangular cuvette**. Dispense **4.0 mL per reading**, leaving 0.5 mL of headspace. The original model and optical path are unconfirmed. For replication, select a nominal 10 mm optical path, verify it on the packaging and use the same cell type throughout.

### 1. Fix the settings

Stop **Live** and **Auto detect**. Choose **Sequential RGBW** → **RGB 8x / W 1x** → **55.6 ms** → **Apply**. Select **New CSV** and choose a fresh file. For commissioning use a separate file from the juice measurements.

### 2. Record the water blank

1. Mark one non-optical side so the cell always faces the same way. Check that 4.0 mL reaches above **32.5 mm from the seat** to cover the 15 mm bore centred at 25 mm. Mark that liquid level. If it is too low, check the cell geometry before continuing.
2. Dispense 4.0 mL of deionised (DI) water away from the enclosure. Remove bubbles, fit the cap and wipe the optical windows dry.
3. Seat the cell fully with the clear faces across the beam. Fit the opaque cover.
4. Enter `water-start` under **Sample ID**, set **Water scans** to at least **5** and press **Set water blank**. Wait for the series to finish. Each scan has its own `capture_id`. The software assigns the shared `blank_id`.

### 3. Check the blank before accepting samples

Leave the water cell in place. Change **Sample ID** to `water-fixed` and press **Capture** five times, waiting for each scan to finish. For `water-reseated`, remove and reinsert the cell in the same orientation **before each of five further captures**. Replace the cover each time. Both sets share a blank. Apply the mean and variation tests to each core channel in each set, and inspect all 18 registers per source for dark counts and clipping.

| Check | Acceptance guide | If it fails |
|---|---|---|
| Mean water transmittance per core channel in each set | 0.95–1.05 | Check orientation, fill height and fingerprints. Reblank. |
| Variation within each five-scan set | 100 × sample standard deviation of T / mean T below 5% | Check for movement, bubbles and loose LEDs. |
| Water signal | Aim below 18,000 counts (90% of full scale) | Check gain and alignment. A changed exposure requires recalibration. |
| Final dark and light registers | Study requires zero dark counts and all counts in 0–19,599 | Inspect shielding and clipping. Keep the original file. |
| Corrected water and sample signals | At least 10 counts in each core channel | Inspect illumination. Flag a persistently opaque sample. |

The first three rows are commissioning targets. The last two describe the study software checks. The 14 core channels, in nm, are **B** 450, 475 · **G** 450, 475, 515, 550, 555 · **R** 555, 600, 640 · **W** 515, 555, 600, 640.

For each source and band, subtract the paired dark count from the illuminated count. Divide the corrected sample by the mean corrected water signal to get transmittance **T**. Apparent absorbance is **−log₁₀(T)**. For example, 500 corrected counts against 1,000 for water gives T = 0.500 and absorbance = 0.301. Retain T above 1 for diagnosis. A zero signal has no finite absorbance.

### Readiness checks for a replica

Check the covered empty holder against the [trigger profile](troubleshooting.md). Use manual capture if it fails. If only the reseated water checks fail, inspect orientation, play and depth. Correct the cause, take a new blank and repeat both sets.

For each prediction method, test fresh 10%, 50% and 100% samples of each drink using the recipe below. Choose a tolerance in advance. One stringent screen requires the correct drink and an error within ±10 percentage points for every sample. Record every insertion, including missed triggers as failures, along with batch, nominal fraction, estimate, signed error, blank ID, raw file and model version. Withhold results after a failure, investigate and repeat with fresh controls. Retain failed records and corrective actions. Repeat commissioning after changing the optics, cell or model.

### 4. Prepare and measure known dilutions

<img src="photos/samples.jpeg" width="460" alt="Rack of rectangular cuvettes arranged by dilution and juice on 12 December">

*Sample rack used on 12 December 2026. The offline study covers blackcurrant, orange and pineapple. Use the recorded sample IDs to identify the analysed series.*

Use **Sainsbury’s orange juice, Sainsbury’s pineapple juice or Sainsbury’s blackcurrant drink** directly from the carton as the stock. Use a calibrated pipette for the scheduled volumes. Verify delivered volumes, including multiple draws. The original study used a 2.5 mL syringe on 8 December and a P1000 on 11 and 12 December. Their delivery tolerances were unverified. The nominal concentration is 100 × stock volume / 4.0 mL. A 100% blackcurrant sample contains undiluted packaged drink.

| Stock (% v/v) | Packaged drink (mL) | DI water (mL) |
|---:|---:|---:|
| 0 | 0.0 | 4.0 |
| 10 | 0.4 | 3.6 |
| 20 | 0.8 | 3.2 |
| 30 | 1.2 | 2.8 |
| 40 | 1.6 | 2.4 |
| 50 | 2.0 | 2.0 |
| 60 | 2.4 | 1.6 |
| 70 | 2.8 | 1.2 |
| 80 | 3.2 | 0.8 |
| 90 | 3.6 | 0.4 |
| 100 | 4.0 | 0.0 |

For **40% orange**, combine 1.6 mL of orange juice with 2.4 mL of DI water. At **50%**, use 2.0 mL of each. Reserve 0% for water blanks and controls. Only the 10–100% levels enter the three-drink model.

1. Label each 4.5 mL cuvette on a non-optical face. Record the product, batch, preparation ID, volumes and date. Use separate tips for water and each stock to prevent carry-over.
2. Working away from the instrument, dispense the two volumes directly into the cuvette for a total of **4.0 mL**. Cap and mix gently. Remove bubbles and wipe the outside dry. Keep the mixing-to-reading interval consistent and reserve independent preparations and days for testing.
3. Open a new measurement CSV and record a fresh water blank of at least five scans in that file. Check a known dilution before measuring unknowns.
4. Enter a unique **Sample ID**, insert the clean, dry, filled cell and replace the light cover. Select **Capture** for one scan or **Repeat 10** for ten. Leave the cell still until completion.
5. Check water every ten sample captures and at the end. If T drifts by more than 5% from unity, flag the interval, investigate and reblank before repeating affected samples. Reblank after changing settings, disturbing optics, reconnecting or opening a new file.
6. Preserve the original CSV. For prediction, make a copy with juice captures and their linked blank rows. Exclude water checks and other control samples from that copy. Keep repeated scans from one preparation together.

### 5. Compare against a reference instrument

<img src="photos/reference.jpeg" width="460" alt="Evolution 220 and computer showing reference spectra alongside the cuvette rack">

*Laboratory reference setup. The Evolution 220 recorded spectra for comparison with the OpenJuice Spectrophotometer.*

We compared only **orange juice, pineapple juice and blackcurrant drink**. Apple juice appears in the laboratory photograph but was never used in the experiment or the model. Match the three products by their recorded sample IDs and dilution levels rather than the position of cartons in the photograph.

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

**Before starting**, use the computer configured in the [setup guide](../dashboard/README.md). Use only blackcurrant drink, orange juice or pineapple juice at 10–100% stock. Never drink a test sample. Prepare each cell away from the instrument. Fill only to **4.0 mL** in a 4.5 mL cell. Leave 0.5 mL of headspace, cap the cell and wipe it dry. A 30% result means 30 mL of stock per 100 mL of final mixture.

1. Put the instrument on a dry, level bench. Plug it into the computer and open the OpenJuice Spectrophotometer dashboard. Check **Connect**. Start **New CSV**, stop **Live** and check **Sequential RGBW**, **RGB 8x / W 1x** and **55.6 ms**.
2. Fill the clear cell to its 4.0 mL line with the supplied DI water away from the instrument. Fit its cap and wipe it dry. Insert it with the mark facing the same way each time. Fit the small light cover. Choose five **Water scans** and press **Set water blank**. Wait for completion.
3. For an immediate estimate, select **Auto detect**. Remove the small cover. Pinch the exposed upper sides of the cell between thumb and forefinger and lift straight up. Wait for **Empty detected**. Fit a dry, capped sample cell and replace the cover. Keep still through the three-second settling period and three scans until the sound. Read the juice name and estimated percentage on the computer or display. Only use the three calibrated juices. The reading gives no information about freshness or fitness to drink.
4. If nothing appears after one minute, stop detection. Check the cover and seating. Restart detection and retry once from the empty prompt. If that fails, log “no automatic result”, stop detection and save a manual scan for the analyst. See [troubleshooting](troubleshooting.md). Ask the analyst to check any “range limit” message.
5. For a known test, enter the true juice, percentage and preparation ID. Choose **Store result**, including for a wrong prediction. For an unknown, record the display separately and use **Discard** to avoid inventing a true label. Stored tests appear under **Results** and in `openjuice_data/detection_results`. Wait for the empty prompt between samples.
6. To save raw measurements for the report model, stop detection and allow the current exposure to finish. Enter the sample ID, then press **Repeat 10**. Keep the cell still until the sound. **Capture** saves one scan. Automatic estimates use a separate history and do not populate this file. Give the raw CSV to the analyst for A6.
7. Press **Stop**, disconnect, unplug USB and remove the cell. Clean the cell away from the instrument. Keep liquids out of the enclosure. It has no verified liquid seal.

**If liquid spills**, stop and keep the device upright. Disconnect USB from a dry point if safe. Follow the [spill response](troubleshooting.md#spill-response) before cleaning or reconnecting.

## A8. Troubleshooting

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

## A9. Licensing and attribution

The OpenJuice Spectrophotometer repository is public. See the [licensing and attribution guide](licensing.md) for the complete scope, credits and exclusions.

| Original material | Licence |
|---|---|
| Software and scripts | [MIT](../LICENSES/MIT.txt) |
| Hardware designs and engineering drawings, including the optical section in report Fig. B.3 | [CERN-OHL-P-2.0](../LICENSES/CERN-OHL-P-2.0.txt) |
| Project documentation, photographs including report Fig. B.4, and experimental data | [CC BY 4.0](../LICENSES/CC-BY-4.0.txt) |

Copyright © 2026 Xiangyi Grace Tan. The coursework report and its typesetting source are reserved. The two figures retain their respective licences when reproduced in the report.

Retain copyright and licence notices and the hardware source location on authorised redistribution. The Arduino core, SparkFun libraries, Adafruit libraries and Python dependencies retain their upstream terms. Manufacturer documents retain their owners’ rights. The [IO Rodeo Open Colorimeter](https://github.com/iorodeo/open_colorimeter) is a design reference.
