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

Use suitable I²C breakout cables or equivalent connections to the labelled module pins. The OLED is optional; its VIN can be connected directly to 3V3 if not using the cable's power lead. All logic operates at 3.3 V. Keep the sensor board's white LED disabled and shield its power indicator. No level shifter or buttons are required. VUSB remains disconnected.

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

## White LED driver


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

For the RGB source, common anode goes to 3.3 V and each cathode has its own resistor to D9, D10 or D11. The common ground connects the Nano, both I²C modules and white driver. The 100 nF and 10 µF capacitors are parallel across 3.3 V and GND. Only one source is enabled per acquisition. See the [costed BOM](bom.md) for the parts required to build one instrument.


## RGB and power diagram

```mermaid
flowchart TD
    V["Nano 3V3"] --> A["RGB common anode"]
    A --> R["Red cathode"]
    A --> G["Green cathode"]
    A --> B["Blue cathode"]
    R --> RR["400–470 Ω"]
    G --> RG["400–470 Ω"]
    B --> RB["400–470 Ω"]
    RR --> D9["D9"]
    RG --> D10["D10"]
    RB --> D11["D11"]
```

## Shared I²C nets

| Nano pin | AS7343 cable | OLED |
| --- | --- | --- |
| 3V3 | Red | VIN / 3V3 supply |
| GND | Black | Black |
| A4 / SDA | Blue | Blue |
| A5 / SCL | Yellow | Yellow |

Check connector labels rather than relying on colours if using a different cable. Insulate any unused or damaged lead. Connect 100 nF and 10 µF capacitors across 3V3/GND; the electrolytic positive terminal goes to 3V3.

## Power-on checks

1. With USB disconnected, inspect for shorts, reversed electrolytic, missing ground and resistor placement. Verify the 2N3904BU package pinout against its datasheet (do not infer pin function from its appearance).
2. Connect USB with external modules disconnected; measure 3V3 relative to GND. Expect approximately 3.3 V.
3. Disconnect USB, add the sensor and optional OLED, reconnect and scan I²C: expect 0x39 and, if fitted, 0x3C/0x3D.
4. Disconnect USB, add LED drivers, reconnect and use individual capture modes to verify white, red, green and blue. Avoid enabling multiple emitters.
5. If any check fails, disconnect power and follow the [troubleshooting guide](troubleshooting.md).

See [BOM](bom.md) and [2N3904 datasheet](https://www.onsemi.com/pdf/datasheet/2n3904-d.pdf). The fitted RGB resistor values and physical RGB LED identification must be recorded during final assembly.
