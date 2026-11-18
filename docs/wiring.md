# Prototype wiring

Draft for bench verification. The wiring assumes an Arduino Uno Rev3, a SparkFun SEN-23220 and the Adafruit 326 STEMMA QT OLED revision.

## Optical path

`White LED → aperture → removable 10 mm cuvette → aperture → AS7343`

Keep the display and other light sources outside the optical chamber. Provide a keyed cuvette slot, an overlapping lid and a removable spill tray. Measure the actual cuvette and board dimensions before final CAD.

## Electrical connections

| Function | Connection |
| --- | --- |
| Power and logging | Laptop USB → Uno USB. All circuit grounds are common. |
| 5 V rail | Uno 5V → OLED VIN, level shifter HV and LED series resistor. |
| 3.3 V rail | Uno 3.3V → AS7343 cable VCC and level shifter LV. |
| SDA | Uno A4/SDA → OLED SDA and shifter HV1. Shifter LV1 → AS7343 SDA. |
| SCL | Uno A5/SCL → OLED SCL and shifter HV2. Shifter LV2 → AS7343 SCL. |
| BLANK button | Uno D2 → momentary normally open button → GND. |
| MEASURE button | Uno D3 → momentary normally open button → GND. |
| Main LED driver | 5 V → 220 Ω → LED anode. LED cathode → 2N3904 collector. Emitter → GND. Uno D6 → 2.2 kΩ → base. Add 10 kΩ from base to GND. |
| Local bypass | Fit 100 nF and 10 µF across the LED driver supply near the circuit. Observe polarity for a polarised capacitor. |

Use one breakout cable for each I²C module. Verify each connector pin against its board labels before powering either module. Use the level shifter for the sensor bus and wire the OLED to the Uno side. Solder and strain-relieve the leads at the level shifter. Keep the sensor board’s white LED disabled and shield or disable its power indicator. Configure both buttons with internal pull-ups and firmware debouncing.

```mermaid
flowchart TD
    PC["Laptop USB and CSV logging"] --> UNO["Arduino Uno Rev3"]
    BTN["BLANK and MEASURE buttons"] --> UNO
    UNO --> OLED["OLED result display"]
    UNO --> SHIFT["5 V to 3.3 V I²C shifter"]
    SHIFT --> SENSOR["AS7343"]
    UNO --> DRIVER["Transistor LED driver"]
    DRIVER --> LED["White LED"]
    LED --> CUV["Juice cuvette"]
    CUV --> SENSOR
```

## Public parts list

This list reflects the bench design and excludes purchasing paperwork. Check component markings before assembly.

| Qty | Description | Manufacturer part |
| ---: | --- | --- |
| 1 | Spectral sensor breakout | SparkFun SEN-23220 |
| 2 | Qwiic-to-breadboard cables | SparkFun 17912 |
| 1 | Bidirectional level shifter | SparkFun BOB-12009 |
| 2 | White LED, one fitted and one spare | Cree C503B-WAN-CBBDB152 |
| 1 | 128 × 64 OLED, STEMMA QT revision | Adafruit 326 |
| 3 | Normally open tactile switches, two fitted and one spare | B3F-4055 |
| 2 | NPN transistor, one fitted and one spare | onsemi 2N3904BU |

The build also uses an Uno Rev3 and USB data cable, breadboard, jumper wires, 220 Ω, 2.2 kΩ and 10 kΩ resistors, 100 nF and 10 µF capacitors, solder, heat-shrink, opaque filament and capped 10 mm cuvettes.

- [Uno Rev3 pinout](https://content.arduino.cc/assets/Pinout-UNOrev3_latest.pdf)
- [SparkFun AS7343 board and jumper details](https://docs.sparkfun.com/SparkFun_Spectral_Sensor_Breakout_AS7343_Qwiic/hardware_overview/)
- [OLED wiring and power](https://learn.adafruit.com/monochrome-oled-breakouts?view=all)
- [2N3904 package pinout](https://www.onsemi.com/pdf/datasheet/2n3904-d.pdf)
