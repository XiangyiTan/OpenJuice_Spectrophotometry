# Run OpenJuice on the PC

1. Open firmware/OpenJuice/OpenJuice.ino in Arduino IDE. Select Arduino Nano 33 BLE Sense Rev2 and its port. Install SparkFun AS7343, SparkFun Toolkit, Adafruit SSD1306, and Adafruit GFX. Upload. Close Serial Monitor.
2. In Anaconda Prompt, navigate into the dashboard directory in the project and run:

   ```
   python -m pip install -r requirements.txt
   python openjuice.py
   ```

3. Select the COM port, connect, and choose New CSV. Capture one reading or start Live. Each capture switches off the OLED while it acquires a dark frame, switches the external lamp on for the illuminated frame, and switches it off again. The OLED then displays the relative 12-band bar spectrum and peak count.
4. Start with 16x gain. Look for clipping (SAT) and low dark-corrected counts (LOW); adjust gain and apply it. Each gain change invalidates the blank. For today use Raw counts or Dark corrected.
5. On calibration day, insert the capped water cuvette, close the enclosure, stop Live and select Set water blank. Then replace with the sample and Capture. Use Transmittance or Absorbance. Keep the optical geometry and gain constant. A fresh blank is required after reconnecting.

The CSV records all 18 raw dark and light registers, including repeated clear/flicker channels, gain, integration time, full scale and blank reference ID. The chart uses only 12 wavelength-selective bands; points are linked as a guide and are not a continuous high-resolution spectrum. Nominal peaks and register order follow the AS7343 datasheet and SMUX configuration note. Raw output depends on source spectrum and channel responsivity. Saturated bands are marked and excluded from calibrated plots. Demo is synthetic and cannot write measurement CSV rows.

- [AS7343 datasheet](https://look.ams-osram.com/m/5f2d27fff9a874d2/original/AS7343-DS001046.pdf)
- [AS7343 SMUX configuration note](https://look.ams-osram.com/m/5c3448d3b168fc42/original/AS7343-SMUX-Configuration-Filter-Channel-Mapping-by-Multiplexing.pdf)

The calibration is an optical blank reference, not a trained juice classification or concentration model. Those require experimental dilution data and independent validation.

The PC plot has an approximate visible-spectrum colour strip aligned to the wavelength axis, and coloured markers for the measured bands. The grey region beyond 780 nm indicates near-infrared, which human vision cannot see. The Adafruit 326 OLED is a monochrome 128 × 64 display, so its bar chart remains white.
