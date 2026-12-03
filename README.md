# Fruit juice spectrophotometer

A USB-powered transmission instrument for classifying fruit juice and estimating its juice fraction in water. A white LED illuminates a removable 10 mm cuvette and an AS7343 measures transmitted light. The Arduino Nano 33 BLE Sense Rev2 uses 3.3 V power and logic; the PC dashboard controls acquisition, plots bands and logs CSV. The OLED shows a compact spectrum.

## Build status

The Nano, external LED driver, AS7343 and OLED passed initial bench checks. The new PC-controlled firmware and dashboard are ready for integration testing. Calibration and juice prediction are pending.

- [PC dashboard setup](dashboard/README.md)
- [Arduino firmware](firmware/OpenJuice/OpenJuice.ino)

- [Wiring and public parts list](docs/wiring.md)
- [Build and evaluation plan](docs/build-plan.md)
- [Report outline and pre-build draft](docs/report-outline.md)

## Repository contents to add as the build progresses

Add firmware and host logging code, versioned CAD and printable exports, a calibration procedure, operating instructions, assembly photos, a troubleshooting guide and the applicable hardware and software licences. Update the wiring after the bench build and use a tagged revision for the report appendix.

## Design references

- [IO Rodeo Open Colorimeter](https://github.com/iorodeo/open_colorimeter) and its [operating guide](https://blog.iorodeo.com/open-colorimeter-user-manual/)
- [IO Rodeo Multichannel Open Colorimeter](https://iorodeo.com/products/multichannel-colorimeter)
- [SparkFun AS7343 Arduino library](https://github.com/sparkfun/SparkFun_AS7343_Arduino_Library)
- [SSD1306Ascii](https://github.com/greiman/SSD1306Ascii)
