# Bill of materials

The following parts are sufficient to build one OpenJuice instrument. Quantities are for a single device, not a purchasing pack. Choose either the RGB or white illumination configuration, or build both for comparison. An OLED display is optional because the desktop dashboard provides all essential controls and measurements.

| Component | Part number / specification | Qty | Requirement | Supplier / documentation | Unit cost (GBP, ex VAT) |
| --- | --- | ---: | --- | --- | ---: |
| Microcontroller | Arduino Nano 33 BLE Sense Rev2 | 1 | Essential | [Arduino documentation](https://docs.arduino.cc/hardware/nano-33-ble-sense-rev2/) | Varies |
| Multispectral sensor | SparkFun AS7343, SEN-23220 | 1 | Essential | [DigiKey](https://www.digikey.co.uk/en/products/detail/sparkfun-electronics/SEN-23220/26769973) | £16.53 |
| RGB LED | Four-pin common-anode RGB LED, nominal Ø10 mm | 1 | Essential for RGB mode | Electronics supplier / equivalent | Varies |
| White LED | Cree C503B-WAN-CBBDB152, Ø5 mm | 1 | Optional alternative illumination | [DigiKey](https://www.digikey.co.uk/en/products/detail/cree-led/C503B-WAN-CBBDB152/21728379) | £0.24 |
| NPN transistor | onsemi 2N3904BU | 1 | Required for white LED | [DigiKey](https://www.digikey.co.uk/en/products/detail/onsemi/2N3904BU/1413) | £0.21 |
| Resistor | 200 Ω, ¼ W | 1 | Required for white LED | Generic | Varies |
| Resistor | 2.2 kΩ, ¼ W | 1 | Required for white LED | Generic | Varies |
| Resistor | 10 kΩ, ¼ W | 1 | Required for white LED | Generic | Varies |
| Resistor | 400–470 Ω, ¼ W | 3 | Required for RGB LED | Generic | Varies |
| Ceramic capacitor | 100 nF, ≥6.3 V | 1 | Essential | Generic | Varies |
| Electrolytic capacitor | 10 µF, ≥6.3 V | 1 | Essential | Generic | Varies |
| Breadboard | Nominal 83 × 55 mm; check enclosure fit | 1 | Essential for breadboard build | Generic | Varies |
| Jumper wires | Breadboard-compatible, assortment | As needed | Essential | Generic | Varies |
| USB data cable | USB to Micro-B, suitable for Nano | 1 | Essential | Generic | Varies |
| OLED display | Adafruit 326, 128 × 64 monochrome | 1 | Optional | [DigiKey](https://www.digikey.co.uk/en/products/detail/adafruit-industries-llc/326/5353680) | £12.88 |
| I²C breakout cable | SparkFun 17912, Qwiic to breadboard | 1 per module if used | Optional wiring convenience | [DigiKey](https://www.digikey.co.uk/en/products/detail/sparkfun-electronics/17912/13998112) | £1.45 |
| Cuvette with cap | Transparent, nominal 10 mm optical path; body fits 14.8 mm pocket | 1 or more | Essential | Laboratory supplier | Varies |
| Thermoplastic thread-forming screws | 3 × 10 mm pan head | 4 | Essential | Generic | Varies |
| Thermoplastic thread-forming screws | 3 × 8 mm, 90° countersunk | 4 | Essential | Generic | Varies |
| Thermoplastic thread-forming screws | 2.5 × 6 mm pan head | 4 | Essential | Generic | Varies |
| Thermoplastic thread-forming screws | 2 × 5 mm pan head | 4 | Required for OLED | Generic | Varies |

Prices are indicative historical DigiKey UK unit prices (November 2026), excluding VAT and delivery. Generic parts and fabrication costs depend on the supplier. The list excludes duplicate spares and non-functional purchases.

## Build notes

- **Illumination:** use either the RGB LED with three independent current-limiting resistors or the white LED with its transistor driver. For the RGB branches, 400 Ω can also be made from two 200 Ω resistors in series per branch. The original RGB LED is unmarked; verify the common-anode configuration and colour mapping before use. Different LED spectra require a new optical calibration.
- **Connections:** the sensor and optional OLED operate on the same 3.3 V I²C bus. Qwiic cables are not mandatory if equivalent connections are made through the labelled breakout pads or suitable connectors. No level shifter, tactile switch or external power supply is required. A push button could be added as an optional future control, but is not supported by the present firmware.
- **Enclosure:** print the parts in [the CAD pack](../cad/README.md), preferably with opaque black PLA to minimise ambient light and internal reflections. Use the same optical geometry and verify dark leakage before calibration. Cover the unused display aperture if omitting the OLED. See the [fastener schedule](../cad/PLA_assembly.md) for head sizes and pilot dimensions.
- **Measurement materials:** clean cuvettes, water and juice samples are needed for calibration and measurements. Follow the [calibration guide](calibration.md) for sample preparation and handling.

Continue with [assembly](assembly.md) and [wiring](wiring.md).
