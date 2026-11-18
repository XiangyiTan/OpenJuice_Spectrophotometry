# Fruit juice spectrophotometer

A USB-powered transmission instrument for classifying fruit juice and estimating its juice fraction in water. A white LED illuminates a removable 10 mm cuvette and an AS7343 measures the transmitted light in multiple bands. An Arduino Uno reads the sensor, operates the LED and buttons, drives the OLED and sends measurements to a laptop for CSV logging.

## Build status

The BOM and draft wiring are ready. Hardware assembly, firmware integration and performance measurements are pending. The wiring assumes a 5 V Arduino Uno Rev3 and the Adafruit 326 STEMMA QT display revision.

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
