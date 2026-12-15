# OpenJuice Spectrophotometer | V5 release terms

Copyright © 2026 Xiangyi Grace Tan. These terms apply to the original work under the rights holder's control distributed in this release. The dated research snapshot identifies the files used in the study. Historical notes inside that snapshot describe the earlier proposal. This notice records the approved terms for V5.

| Material | Licence | Text |
|---|---|---|
| Original software, firmware, desktop dashboard and analysis scripts | MIT | [MIT](../LICENSES/MIT.txt) |
| Original hardware designs, CAD, printable design files, mechanical drawings, circuit diagrams and technical design drawings including Figure B.3 | CERN-OHL-P-2.0 | [CERN Open Hardware Licence v2, Permissive](../LICENSES/CERN-OHL-P-2.0.txt) |
| Original project documentation, experimental data, original photographs including Figure B.4, and other original illustrations outside the hardware drawings | CC BY 4.0 | [Creative Commons Attribution 4.0 International](../LICENSES/CC-BY-4.0.txt) |

Suggested credit for original CC BY materials: Xiangyi Grace Tan, *OpenJuice Spectrophotometer*, 2026, [project source](https://github.com/XiangyiTan/OpenJuice_Spectrophotometry), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Identify modifications and retain applicable attribution and notices.

The coursework report as a whole and its original typesetting source are reserved. Individually licensed assets keep their stated terms when included in the report. The licences above do not cover University or college marks, other third-party marks, templates, external software, supplier materials, third-party data or any contributions for which the author lacks permission. Those materials retain their own terms. No endorsement is implied.

Consult each licence text for conditions and warranty disclaimers. Keep the copyright and licence notices with redistributed software and retain notices on hardware design sources. The [historical study revision](https://github.com/XiangyiTan/OpenJuice_Spectrophotometry/tree/b34613458f0a474f1afda7f41e7a445b1cc47e4b) identifies the tested build. Retain its original file paths when reproducing the study.

## Source files and reuse

The [optical section](../cad/enclosure_path_section.png), [wiring drawing](OpenJuice_Wiring.svg) and [CAD sources](../cad/README.md) are technical design materials under CERN-OHL-P-2.0. The [interior photograph](photos/interior.png) is CC BY 4.0. The [print pack](../cad/print-rgbw.zip) includes editable OpenSCAD files and STL exports. The [V5 archive](../releases/v5/) includes the same release terms in `RELEASE-RIGHTS/`. Read them before reusing files from its historical snapshot. The older licence notices in that snapshot are retained as records.

## Third-party notices

The project uses external libraries as dependencies; their original licences remain applicable. Consult the installed version's licence file when distributing dependency source or binaries.

| Upstream project | Role |
| --- | --- |
| [Arduino Mbed OS core](https://github.com/arduino/ArduinoCore-mbed) | Board support |
| [SparkFun AS7343 library](https://github.com/sparkfun/SparkFun_AS7343_Arduino_Library) | Sensor access |
| [SparkFun Toolkit](https://github.com/sparkfun/SparkFun_Toolkit) | Library dependency |
| [Adafruit SSD1306](https://github.com/adafruit/Adafruit_SSD1306) and [Adafruit GFX](https://github.com/adafruit/Adafruit-GFX-Library), [Adafruit BusIO](https://github.com/adafruit/Adafruit_BusIO) | Display and device communication |
| [pySerial](https://github.com/pyserial/pyserial) | Serial transport |
| [Matplotlib](https://github.com/matplotlib/matplotlib) | Plotting |
| [NumPy](https://github.com/numpy/numpy) | Numerical operations |
| [pandas](https://github.com/pandas-dev/pandas), [SciPy](https://github.com/scipy/scipy), [scikit-learn](https://github.com/scikit-learn/scikit-learn), [joblib](https://github.com/joblib/joblib) | Tables, numerical models and persistence |

[IO Rodeo Open Colorimeter](https://github.com/iorodeo/open_colorimeter) is a design reference. No upstream ownership is asserted. Manufacturer datasheets and linked documentation are not relicensed by the project. Retain upstream notices for any subsequently incorporated material.
