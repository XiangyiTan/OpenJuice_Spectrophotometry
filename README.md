# OpenJuice Spectrophotometer

Cambridge ST1 · 2026 · RGBW transmission · AS7343

A compact, USB-powered spectrophotometer for identifying fruit drinks and estimating their dilution in water.

**[Operate a prepared instrument](docs/operation.md) · [Build and calibrate](docs/manual.md) · [Reproduce the results without hardware](docs/reproduce.md)**

<table>
<tr><td width="54%"><img src="docs/photos/assembly.png" alt="Annotated assembly with fasteners, optical path, breadboard and display"></td><td width="46%"><img src="docs/photos/instrument.jpeg" alt="Assembled prototype showing Scan 1/3 on its OLED"></td></tr>
<tr><td><b>Assembly.</b> The cuvette sits between the two LEDs and the AS7343. <a href="docs/bom.md">Bill of materials</a></td><td><b>In operation.</b> The sample is covered and the OLED shows the first of three automatic scans.</td></tr>
</table>

[Troubleshooting](docs/troubleshooting.md) · [CAD and print files](cad/README.md) · [Release terms and attribution](docs/licensing.md)

## Verify the study results

[Download the V5 analysis ZIP](https://raw.githubusercontent.com/XiangyiTan/OpenJuice_Spectrophotometry/main/releases/v5/OpenJuice-Spectrophotometer-v5-Analysis.zip) · [SHA-256](releases/v5/SHA256SUMS.txt) · [Full instructions](docs/reproduce.md) · [Original study files](https://github.com/XiangyiTan/OpenJuice_Spectrophotometry/tree/b34613458f0a474f1afda7f41e7a445b1cc47e4b)

Compare the ZIP with the linked SHA-256 before extracting it to a fresh directory. Open a terminal next to **START-HERE.md** and run the following with Python 3.12. No hardware or extra packages are required for the quick check.

~~~text
python -B verify_supplement.py
~~~

A successful check ends with **PASS selected checks**. For nested refits follow **START-HERE.md** in the archive. Keep new instrument recordings in a separate directory. The study snapshot preserves earlier names, setup notes and licensing proposals. For V5 use [the release terms](docs/licensing.md).

## What the instrument measures

The instrument answers two questions about a small liquid sample. Which of the calibrated drinks does it most closely resemble, and how much of the sample came from the carton? Place 4.0 mL in a removable cuvette, close the light cover and start a scan. The dashboard and OLED show the estimated drink and percentage. A reading of 40% means an estimated 1.6 mL of the packaged drink in 4.0 mL of mixture.

We selected three Sainsbury’s products for testing — **blackcurrant drink, orange juice and pineapple juice**. The percentage refers to the product as sold, including any water already in it. Pure deionised water provides the 0% reference. The model covers 10–100% by volume and cannot assess freshness or reliably identify other products.

An Arduino Nano 33 BLE Sense Rev2 switches red, green, blue and white light through the cell in sequence. An AS7343 measures transmission in discrete wavelength bands. The software subtracts background counts and compares each band with water. The resulting pattern reflects both absorption and scattering, so changing the drink, optics or cell can affect the estimate.

**For a quick reading**, use [Auto detect](docs/operation.md). It combines three scans and keeps a separate results history. **For experiments**, use [Capture or Repeat](dashboard/README.md) to record raw counts and blanks, then explore the spectra and assess predictions in the Analysis tab.

### How well did it work?

In the [offline study](docs/reproduce.md), we held out each recording day in turn. The model identified **129 of 138 sample groups (93.5%)**. The mean absolute error in dilution was **8.18 percentage points**. Only **67 of 138** groups had both the right drink and the nearest 10% level correct. These results describe the offline model. The live dashboard uses a separate model. It identified 15 of 25 saved three-scan events. Missed triggers have no entry in that history.

[Study results](docs/performance-report.md) · [Request the coursework report](docs/performance-report.md#coursework-report) · [Licences](docs/licensing.md)

## Build and use

[How the holder reduces spill risk](docs/assembly.md#spill-prevention-and-holder-design) · [What to do after a spill](docs/troubleshooting.md#spill-response)

The [complete manual](docs/manual.md) uses A1–A9 for the nine build and use topics covered in Appendix B of the report. The estimate is **£41.43** with a reused Nano, or **£70.73** including its replacement, before delivery and additional VAT. Download the whole repository at one revision so the firmware, software and drawings stay together.

| Section | Start here | What to check |
|---|---|---|
| 1 | [Parts and suppliers](docs/bom.md) | Both LEDs, 3.3 V components and [budget](docs/manual.md#a1-materials-and-expenditure) |
| 2 | [CAD and tools](cad/README.md) · [STLs and source](cad/print-rgbw.zip) · [Saved plate](cad/OpenJuice_p2s.gcode.3mf) | Review the bed temperature warning and print both fit tests first |
| 3 | [Illustrated assembly](docs/assembly.md) | Sensor towards USB, clear optical path, secure dual source |
| 4 | [Wiring](docs/wiring.md) · [Vector diagram](docs/OpenJuice_Wiring.svg) | Shared ground, LED polarity and individual resistors |
| 5 | [Setup](dashboard/README.md) · [Firmware](firmware/OpenJuice/OpenJuice.ino) · [Dashboard](dashboard/openjuice.py) | Protocol 5 and complete dark/data pairs |
| 6 | [Calibration](docs/calibration.md) | Check water after reinsertion and test a known dilution |
| 7 | [Operator card](docs/operation.md) | Use a dry capped cell and save the right file |
| 8 | [Troubleshooting](docs/troubleshooting.md) | Repeat controls after repair |
| 9 | [Licensing and attribution](docs/licensing.md) | MIT · CERN-OHL-P-2.0 · CC BY 4.0 |

Use the [build record](docs/submission-checklist.md) to record commissioning results. Earlier experimental plans and single-source drawings describe development options. The RGBW manual governs this build.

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

Copyright © 2026 Xiangyi Grace Tan. See [licences by material](LICENSE.md) for reuse.
