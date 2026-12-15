# Licensing and attribution

## Proposed release terms

OpenJuice is currently private. The following licence package is prepared for author approval; inclusion of the texts does not itself announce a public release or grant a licence to the project. Confirm ownership and the university's coursework requirements before activating these terms.

| Original material | Intended licence | Full text |
| --- | --- | --- |
| Mechanical CAD, STL, hardware and wiring design | CERN-OHL-P-2.0 | [Licence](../LICENSES/CERN-OHL-P-2.0.txt) |
| Firmware and desktop dashboard | MIT | [Licence](../LICENSES/MIT.txt) |
| Original documentation and drawings | CERN-OHL-P-2.0 for hardware documentation; MIT for software documentation | As above |

Once approved, identify the applicable licence in source and documentation headers, preserve copyright and licence notices in redistributions, and supply the source location for hardware when applicable. Both licences include warranty disclaimers; review the actual texts before redistribution. Study scripts, experimental data and photographs require separate release decisions.

## Third-party notices

The project uses external libraries as dependencies; their original licences remain applicable. Consult the installed version's licence file when distributing dependency source or binaries.

| Upstream project | Role |
| --- | --- |
| [Arduino Mbed OS core](https://github.com/arduino/ArduinoCore-mbed) | Board support |
| [SparkFun AS7343 library](https://github.com/sparkfun/SparkFun_AS7343_Arduino_Library) | Sensor access |
| [SparkFun Toolkit](https://github.com/sparkfun/SparkFun_Toolkit) | Library dependency |
| [Adafruit SSD1306](https://github.com/adafruit/Adafruit_SSD1306) and [Adafruit GFX](https://github.com/adafruit/Adafruit-GFX-Library) | Display |
| [pySerial](https://github.com/pyserial/pyserial) | Serial transport |
| [Matplotlib](https://github.com/matplotlib/matplotlib) | Plotting |
| [NumPy](https://github.com/numpy/numpy) | Numerical operations |
| [pandas](https://github.com/pandas-dev/pandas), [SciPy](https://github.com/scipy/scipy), [scikit-learn](https://github.com/scikit-learn/scikit-learn), [joblib](https://github.com/joblib/joblib) | Tables, numerical models and persistence |

[IO Rodeo Open Colorimeter](https://github.com/iorodeo/open_colorimeter) is a design reference; no upstream ownership is asserted. Manufacturer datasheets and linked documentation are not relicensed by OpenJuice. Retain upstream notices for any subsequently incorporated material.

Before submission, confirm the intended licences, add active licence notices after approval, identify bundled third-party material if any, and verify marker access to the private timestamped repository.
