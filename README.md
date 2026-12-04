# OpenJuice

**An open-source-style, low-cost multispectral instrument for fruit juice analysis.**

OpenJuice measures how much light passes through a liquid sample. It is designed to identify fruit juices and estimate their volume fraction in water using a small optical sensor, a removable cuvette and a USB-connected computer. The aim is to make the instrument reproducible using readily available electronics and 3D printing.

![OpenJuice enclosure CAD render](cad/enclosure_closed.png)

*Current enclosure design; the first physical print is available, but final fit and optical validation are pending.*

## How it works

A controlled LED shines through the cuvette towards an AS7343 spectral sensor. The Nano switches the source off to measure background light, then switches it on to measure transmitted light. The computer subtracts the background and compares the result with a water reference. Different juices absorb and scatter light differently across the measured bands, providing features for subsequent classification and concentration estimation.

The instrument uses either a white LED or sequential red, green and blue illumination. White illumination provides broad spectral coverage; separate RGB measurements provide different illumination conditions. Their relative usefulness must be established experimentally. The sensor measures discrete wavelength bands, not a continuous spectrometer trace. The OLED provides local status and the computer displays spectra and records raw measurements.

**Development status (4 December 2026):** electronics, LED switching, display and desktop interface have been bench tested; the enclosure has been printed. Integrated testing, optical calibration and validated juice predictions are still outstanding.

## Build and use guide

The following nine sections follow the documentation requirements of the Principles of Sensing coursework in order.

## 1. Bill of materials

The essential components are an Arduino Nano 33 BLE Sense Rev2, a SparkFun AS7343 breakout, an LED illumination circuit and a light-shielding printed enclosure. The OLED is optional; the desktop dashboard provides all controls. The instrument operates from USB at 3.3 V without a level shifter or external power supply.

The build BOM lists quantities for one instrument, required and optional parts, component values, supplier links and indicative unit costs. Opaque black PLA is recommended for the enclosure.

→ [Build BOM, part numbers and suppliers](docs/bom.md)

## 2. 3D design files, drawings and tools

The enclosure holds the breadboard, screen and removable optical module. Opposing LED and detector apertures establish an optical path through the cuvette. A removable cap and opaque walls are intended to reduce ambient light. Interchangeable LED cartridges allow comparison of illumination methods without redesigning the case.

![Internal layout](cad/enclosure_layout.png)

→ [Mechanical design, dimensions and tools](cad/README.md) · [STL and source download](cad/enclosure_print_pack.zip) · [Fastener schedule](cad/PLA_assembly.md)

## 3. Assembly instructions

Print the parts, verify the cuvette and screw fit, assemble the optical module, wire the electronics, then mount the breadboard and OLED. Test the electrical system before closing the enclosure and test light exclusion before introducing liquids.

→ [Step-by-step illustrated assembly](docs/assembly.md)

## 4. Wiring diagrams

The two I²C modules share A4 (SDA), A5 (SCL), 3.3 V and ground. The white LED is switched through a transistor from D6; the common-anode RGB LED uses three separate current-limiting resistors on D9–D11. The Nano's unbridged VUSB pin is not used.

→ [Pin-to-pin wiring, diagrams and electrical checks](docs/wiring.md)

## 5. Firmware and software setup

The Arduino firmware controls illumination, acquisition and OLED status. The Python dashboard controls the instrument, plots the measured bands and saves raw dark and illuminated counts with acquisition metadata. The visible-spectrum colour strip is a wavelength guide rather than a measurement of perceived colour.

→ [Installation and connection instructions](dashboard/README.md) · [Arduino firmware](firmware/OpenJuice/OpenJuice.ino) · [Desktop application](dashboard/openjuice.py)

## 6. Calibration procedure

Use a water reference at the same optical geometry, gain and illumination as the sample. Dark subtraction compensates for background counts. Dividing the corrected sample signal by the corrected water reference gives apparent transmittance; its negative base-10 logarithm gives apparent absorbance.

Optical referencing and juice-model calibration are different tasks. The former is implemented in the dashboard; the latter requires labelled samples and independent validation.

→ [Calibration protocol and acceptance checks](docs/calibration.md) · [Experimental plan](docs/build-plan.md)

## 7. Operating instructions

Connect the instrument, select a CSV file and illumination mode, establish a water blank and insert a clean capped sample. Press Capture to save a measurement. The dashboard supports raw counts, dark-corrected counts, transmittance and absorbance; the OLED indicates instrument activity. No physical push buttons are needed.

→ [Quick-start guide for non-technical users](docs/operation.md)

## 8. Troubleshooting

The guide covers electrical power, I²C communication, LED polarity, serial connection, optical leakage, saturation, weak channels, unstable references, print fit and sample handling. Where possible it gives an observable check before suggesting a corrective action.

→ [Troubleshooting and recovery guide](docs/troubleshooting.md)

## 9. Licensing

The proposed release uses CERN-OHL-P-2.0 for original hardware designs and MIT for original software. Full proposed licence texts and upstream attribution are provided. The repository remains private pending author confirmation and release approval.

→ [Licence scope, texts and third-party notices](docs/licensing.md)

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

## Development and coursework

[Submission checklist](docs/submission-checklist.md) · [Report outline](docs/report-outline.md) · [Sample manifest](data/sample_manifest.csv)

The documentation is written for replication. Proposed procedures and design dimensions are identified separately from verified experimental results. A final report appendix will reproduce the complete documentation and link a timestamped repository revision for code and CAD.
