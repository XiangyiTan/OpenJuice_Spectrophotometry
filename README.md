# OpenJuice — fruit juice spectrophotometer

A USB-powered transmission instrument designed to identify fruit juice and estimate its volume fraction in water. White or sequential RGB illumination passes through a removable cuvette and the AS7343 measures transmitted light. An Arduino Nano 33 BLE Sense Rev2 controls illumination, the monochrome OLED and USB acquisition. The desktop dashboard plots spectral bands and saves CSV.

![Current enclosure CAD render](cad/enclosure_closed.png)

*CAD render of the printable enclosure. Final assembled fit and optical checks are pending.*

## Build status

**4 December 2026.** The 3.3 V electronics, white and RGB LED control, AS7343, OLED and PC interface have passed initial bench checks. The enclosure has been printed. Final assembly, optical calibration, reference instrument comparison and validated juice predictions are pending.

| Task | Guide |
| --- | --- |
| Hardware and cost | [Wiring](docs/wiring.md) · [BOM](docs/bom.md) |
| Print and assemble | [CAD and STL pack](cad/README.md) · [Assembly](docs/assembly.md) |
| Install software | [Dashboard setup](dashboard/README.md) · [Firmware](firmware/OpenJuice/OpenJuice.ino) |
| Operate and calibrate | [Operating procedure](docs/operation.md) |
| Collect data and evaluate | [Evaluation plan](docs/build-plan.md) · [Sample manifest](data/sample_manifest.csv) |
| Troubleshoot | [Troubleshooting](docs/troubleshooting.md) |
| Coursework | [Submission checklist](docs/submission-checklist.md) · [Report outline](docs/report-outline.md) |

## Measurement architecture

```mermaid
flowchart TD
    PC["PC dashboard / CSV"] <--> N["Nano 33 BLE Sense Rev2"]
    N --> OLED["OLED"]
    N --> LED["White or sequential RGB illumination"]
    LED --> C["Removable cuvette"]
    C --> S["AS7343"]
    S --> N
```

The current software displays measured spectra and, after a water blank, apparent band transmittance and absorbance. Juice prediction will be developed from labelled experimental data.

## Licensing

This repository is currently private. Proposed release licences are MIT for original software and CERN-OHL-P-2.0 for original hardware, pending author confirmation. Third-party libraries retain their upstream licences.

## Design references

- [IO Rodeo Open Colorimeter](https://github.com/iorodeo/open_colorimeter) and its [operating guide](https://blog.iorodeo.com/open-colorimeter-user-manual/)
- [IO Rodeo Multichannel Open Colorimeter](https://iorodeo.com/products/multichannel-colorimeter)
- [SparkFun AS7343 Arduino library](https://github.com/sparkfun/SparkFun_AS7343_Arduino_Library)
- [SSD1306Ascii](https://github.com/greiman/SSD1306Ascii)
