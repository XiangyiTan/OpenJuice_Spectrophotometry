# Firmware, software and verification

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

[Full manual and numbered sections A1–A9](../docs/manual.md) · [Project home](../README.md)
