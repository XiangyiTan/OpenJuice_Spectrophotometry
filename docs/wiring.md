# Prototype wiring

Updated bench configuration: Arduino Nano 33 BLE Sense Rev2, SparkFun SEN-23220 and Adafruit 326 STEMMA QT OLED. The Nano operates at 3.3 V. The sensor and OLED responded to an I²C scan and the external LED blink test succeeded.

## Optical path

`White LED → aperture → removable 10 mm cuvette → aperture → AS7343`

Keep the display and other light sources outside the optical chamber. Provide a keyed cuvette slot, an overlapping lid and a removable spill tray. Measure the actual cuvette and board dimensions before final CAD.

## Electrical connections

| Function | Connection |
| --- | --- |
| Power and logging | Laptop USB → Nano USB. All circuit grounds are common. |
| 3.3 V rail | Nano 3V3 → AS7343 red wire, OLED VIN pin and LED series resistor. |
| SDA | Nano A4/SDA → OLED and AS7343 blue wires. |
| SCL | Nano A5/SCL → OLED and AS7343 yellow wires. |
| Main LED driver | 3.3 V → 200 Ω → LED anode. LED cathode → 2N3904 collector. Emitter → GND. Nano D6 → 2.2 kΩ → base; 10 kΩ base to GND. |
| Local bypass | Fit 100 nF and 10 µF across 3.3 V and GND near the driver; electrolytic positive to 3.3 V. |
| RGB LED (common anode) | Common to 3.3 V; red cathode via 400–470 Ω to D9, green via its own resistor to D10, blue via its own resistor to D11. LOW turns the selected die on. Only one source is illuminated at once. |

Use one breakout cable for each I²C module; the damaged OLED red wire is insulated and replaced by a separate jumper to VIN. All logic operates at 3.3 V. Keep the sensor board's white LED disabled and shield its power indicator. The purchased level shifter and buttons are unused in the current PC-controlled build. VUSB remains disconnected.

```mermaid
flowchart TD
    PC["Laptop USB dashboard"] <--> UNO["Arduino Nano 33 BLE Sense Rev2"]
    UNO --> OLED["OLED result display"]
    UNO <--> SENSOR["AS7343"]
    UNO --> DRIVER["Transistor LED driver"]
    DRIVER --> LED["White LED"]
    LED --> CUV["Juice cuvette"]
    CUV --> SENSOR
```

## Public parts list

### Driver connection diagram

```mermaid
flowchart TD
    V["3.3 V"] --> R["200 ohm"]
    R --> W["White LED anode"]
    W --> Q["2N3904 collector / emitter"]
    Q --> G["GND"]
    D["Nano D6"] --> RB["2.2 kohm"]
    RB --> B["Transistor base"]
    B --> Q
    B --> PD["10 kohm"]
    PD --> G
```

For the RGB source, common anode goes to 3.3 V and each cathode has its own resistor to D9, D10 or D11. The common ground connects the Nano, both I²C modules and white driver. The 100 nF and 10 µF capacitors are parallel across 3.3 V and GND. Only one source is enabled per acquisition. See the [costed BOM](bom.md) for parts used and unused.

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

The build also uses a Nano 33 BLE Sense Rev2 and USB data cable, breadboard, jumper wires, 200 Ω, 2.2 kΩ and 10 kΩ resistors, 100 nF and 10 µF capacitors, solder, heat-shrink, opaque filament and capped 10 mm cuvettes.

- [Nano 33 BLE Sense Rev2 manual](https://docs.arduino.cc/tutorials/nano-33-ble-sense-rev2/cheat-sheet/)
- [SparkFun AS7343 board and jumper details](https://docs.sparkfun.com/SparkFun_Spectral_Sensor_Breakout_AS7343_Qwiic/hardware_overview/)
- [OLED wiring and power](https://learn.adafruit.com/monochrome-oled-breakouts?view=all)
- [2N3904 package pinout](https://www.onsemi.com/pdf/datasheet/2n3904-d.pdf)
