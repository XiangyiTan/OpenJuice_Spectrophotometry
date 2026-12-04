# Run OpenJuice on the PC

1. Open firmware/OpenJuice/OpenJuice.ino in Arduino IDE. Select Arduino Nano 33 BLE Sense Rev2 and its port. Install SparkFun AS7343, SparkFun Toolkit, Adafruit SSD1306, and Adafruit GFX. Upload. Close Serial Monitor.
2. In Anaconda Prompt, navigate into the dashboard directory in the project and run:

   ```
   python -m pip install -r requirements.txt
   python openjuice.py
   ```

3. Select the COM port, connect, and choose New CSV. Select White (D6), Red (D9), Green (D10), Blue (D11), or Sequential RGB. Capture one reading or start Live. RGB mode measures red, green and blue individually in one capture; the PC overlays the three traces. Every source gets its own dark and illuminated readings, with all other lights off. The lamp stays on for approximately 800 ms per source. Live mode sends intermediate previews about every 200 ms during illumination and the plot updates immediately. Only the final reading per source is logged; the traces can represent different acquisition times. The OLED keeps its last completed frame visible during acquisition and updates at the end of each source. Shield it from the optical chamber and evaluate any remaining light leakage.
4. Start with 16x gain. Look for clipping (SAT) and low dark-corrected counts (LOW); adjust gain and apply it. Each gain change invalidates the blank. Before calibration use Raw counts or Dark corrected.
5. To calibrate, insert the capped water cuvette, close the enclosure, stop Live and select Set water blank. This stores separate references for each selected source (all three in sequential RGB). Then replace with the sample and Capture. Use Transmittance or Absorbance. Keep the optical geometry and gain constant. A fresh blank is required after reconnecting, changing gain or starting a new CSV.

The CSV records all 18 raw dark and light registers, including repeated clear/flicker channels, gain, integration time, full scale, illumination and blank reference ID. A shared capture ID groups sequential RGB rows. Use a new CSV with this firmware revision. The chart uses 12 wavelength-selective bands; lines are guides between discrete measurements. Raw output depends on source spectrum and channel responsivity. Saturated or very weak bands are excluded from calibrated plots. Demo is synthetic and cannot write measurement CSV rows.

### RGB wiring

Common anode to Nano 3.3 V; red, green and blue cathodes to D9, D10 and D11 through separate 400–470 ohm resistors (two 200 ohm resistors in series per channel also work). Only one source is active at a time. D6 retains the existing white LED transistor driver. RGB and white sources have distinct calibration references. Upload the updated firmware and restart the dashboard together (protocol v2).

- [AS7343 datasheet](https://look.ams-osram.com/m/5f2d27fff9a874d2/original/AS7343-DS001046.pdf)
- [AS7343 SMUX configuration note](https://look.ams-osram.com/m/5c3448d3b168fc42/original/AS7343-SMUX-Configuration-Filter-Channel-Mapping-by-Multiplexing.pdf)

The calibration is an optical blank reference, not a trained juice classification or concentration model. Those require experimental dilution data and independent validation.

The PC plot has an approximate visible-spectrum colour strip aligned to the wavelength axis, and coloured markers for the measured bands. The grey region beyond 780 nm indicates near-infrared, which human vision cannot see. The Adafruit 326 OLED is a monochrome 128 × 64 display, so its bar chart remains white.

## Reproducible setup checks

Download or clone the entire repository, not just the Python file. In Arduino IDE Board Manager install Arduino Mbed OS Nano Boards (bench configuration 4.6.0). In Library Manager install SparkFun AS7343 (1.0.0), SparkFun Toolkit (1.2.1), Adafruit GFX (2.0.0) and Adafruit SSD1306 (2.5.18), including prompted dependencies. Choose Nano 33 BLE Sense Rev2, compile and upload; if library versions differ, record them. Use a Python environment with Tk available and install the dependencies from [requirements.txt](requirements.txt). Close the Arduino Serial Monitor before connecting from the dashboard.

Verify that individual source captures switch only the intended LED, a complete RGB capture contains three rows with one capture ID, and Demo is not used for experimental captures. See [calibration](../docs/calibration.md) and [operation](../docs/operation.md).
