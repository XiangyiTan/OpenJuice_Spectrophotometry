# Firmware, software and verification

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

[Full manual and numbered sections A1–A9](../docs/manual.md) · [Project home](../README.md)
