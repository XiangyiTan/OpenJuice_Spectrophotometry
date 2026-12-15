# OpenJuice

OpenJuice measures the light transmitted through a removable cuvette under red, green, blue and white illumination. A Nano 33 BLE Sense Rev2 reads an AS7343 sensor. The desktop dashboard records measurements and estimates the juice type and stock fraction in water.

**[Operate a prepared instrument](docs/operation.md) · [Build and calibrate](docs/manual.md) · [Reproduce the results without hardware](docs/reproduce.md)**

<table>
<tr><td width="54%"><img src="docs/photos/assembly.png" alt="Annotated assembly with fasteners, optical path, breadboard and display"></td><td width="46%"><img src="docs/photos/instrument.jpeg" alt="Assembled OpenJuice showing Scan 1/3 on its OLED"></td></tr>
<tr><td><b>Assembly.</b> The cuvette sits between the two LEDs and the AS7343.</td><td><b>In operation.</b> The sample is covered and the OLED shows the first of three automatic scans.</td></tr>
</table>

## What the prototype measured

The December study covered blackcurrant, orange and pineapple at 10–100% v/v in ten percentage point steps. With each day held out in turn, the offline model identified **129 of 138 groups (93.5%)**. The mean absolute concentration error was **8.18 percentage points**. Only **67 of 138** groups had both the correct type and nearest dilution level. Treat the fraction as an estimate. The study did not assess freshness or other products.

The sensor measures discrete bands. Each dark-corrected reading is divided by its matching water signal. Absorbance is apparent because suspended particles scatter light and the filters transmit a range of wavelengths. A change in LED placement, product or cuvette can change the calibration.

**Choose the right recording mode.** Auto detect uses a three-scan dashboard model and a separate history. For the study workflow use manual **Capture** or **Repeat 10** with a water blank in the raw CSV. The offline scores above apply only to the held-out analysis.

## Build and use

The [complete manual](docs/manual.md) follows section 4 of the coursework brief. Download the whole repository at one revision so the firmware, software and drawings stay together.

| Section | Start here | What to check |
|---|---|---|
| 1 | [Parts and suppliers](docs/bom.md) | Both LEDs, 3.3 V components and [budget](docs/manual.md#a1-materials-and-expenditure) |
| 2 | [CAD and tools](cad/README.md) · [STLs and source](cad/print-rgbw.zip) | Print the two fit tests first |
| 3 | [Illustrated assembly](docs/assembly.md) | Sensor towards USB, clear optical path, secure dual source |
| 4 | [Wiring](docs/wiring.md) · [Vector diagram](docs/OpenJuice_Wiring.svg) | Shared ground, LED polarity and individual resistors |
| 5 | [Setup](dashboard/README.md) · [Firmware](firmware/OpenJuice/OpenJuice.ino) · [Dashboard](dashboard/openjuice.py) | Protocol 5 and complete dark/data pairs |
| 6 | [Calibration](docs/calibration.md) | Check water after reinsertion and test a known dilution |
| 7 | [Operator card](docs/operation.md) | Use a dry capped cell and save the right file |
| 8 | [Troubleshooting](docs/troubleshooting.md) | Repeat controls after repair |
| 9 | [Licensing and attribution](docs/licensing.md) | Private project with proposed release terms |

Use the [build record](docs/submission-checklist.md) for outstanding measurements, photos and submission checks. Earlier experimental plans and single-source drawings describe development options. The RGBW manual governs this build.

## References

1. IO Rodeo, [Open Colorimeter](https://github.com/iorodeo/open_colorimeter) and [user manual](https://blog.iorodeo.com/open-colorimeter-user-manual/). Design precedents for open hardware and water-referenced optical measurements.
2. IO Rodeo, [Multichannel Colorimeter](https://iorodeo.com/products/multichannel-colorimeter). Related multispectral instrument.
3. SparkFun, [AS7343 breakout hardware guide](https://docs.sparkfun.com/SparkFun_Spectral_Sensor_Breakout_AS7343_Qwiic/hardware_overview/) and [Arduino library](https://github.com/sparkfun/SparkFun_AS7343_Arduino_Library).
4. ams OSRAM, [AS7343 datasheet](https://look.ams-osram.com/m/5f2d27fff9a874d2/original/AS7343-DS001046.pdf) and [SMUX channel mapping](https://look.ams-osram.com/m/5c3448d3b168fc42/original/AS7343-SMUX-Configuration-Filter-Channel-Mapping-by-Multiplexing.pdf).
5. Arduino, [Nano 33 BLE Sense Rev2 documentation](https://docs.arduino.cc/hardware/nano-33-ble-sense-rev2/).
6. Adafruit, [Monochrome OLED guide](https://learn.adafruit.com/monochrome-oled-breakouts) and [SSD1306 library](https://github.com/adafruit/Adafruit_SSD1306).
7. onsemi, [2N3904 datasheet](https://www.onsemi.com/pdf/datasheet/2n3904-d.pdf).
8. IUPAC Gold Book, [Beer–Lambert law](https://goldbook.iupac.org/terms/view/B00626). The ideal relationship motivates apparent absorbance; scattering and finite bandwidth limit its application to juice.
9. CERN, [Open Hardware Licence version 2](https://ohwr.org/project/cernohl/wikis/home); SPDX, [CERN-OHL-P-2.0](https://spdx.org/licenses/CERN-OHL-P-2.0.html) and [MIT](https://spdx.org/licenses/MIT.html).
