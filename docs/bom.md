# Bill of materials and expenditure

**One instrument with OLED.** Count the parts fitted to one device. The table excludes spare parts, unused purchases and optional test pieces. Prices are November 2026 DigiKey UK unit prices before VAT and delivery, with a separate estimate for filament.

| Component and supplier | Qty | Unit | Amount |
|---|---:|---:|---:|
| [SparkFun SEN-23220 AS7343 breakout](https://www.digikey.co.uk/en/products/detail/sparkfun-electronics/SEN-23220/26769973) | 1 | £16.53 | £16.53 |
| [Adafruit 326 SSD1306 OLED, 128 × 64](https://www.digikey.co.uk/en/products/detail/adafruit-industries-llc/326/5353680) | 1 | £12.88 | £12.88 |
| [Cree C503B-WAN-CBBDB152 white LED, Ø5 mm](https://www.digikey.co.uk/en/products/detail/cree-led/C503B-WAN-CBBDB152/21728379) | 1 | £0.24 | £0.24 |
| [onsemi 2N3904BU NPN, TO-92](https://www.digikey.co.uk/en/products/detail/onsemi/2N3904BU/1413) for white LED | 1 | £0.21 | £0.21 |
| **Priced electronics** | | | **£29.86** |
| Black PLA, four parts at solid volume | 0.1937 kg | £26.99/kg | £5.23 |
| **Estimated subtotal** | | | **£35.09** |

This leaves **£39.91** of the £75 allowance before wiring, unpriced items and charges. Count only fitted leads. Where a [SparkFun 17912 Qwiic cable](https://www.digikey.co.uk/en/products/detail/sparkfun-electronics/17912/13998112) is used, add £1.45 per cable. The photograph confirms jumper wiring but does not identify the cable part numbers. With two purchased cables the subtotal would be £37.99.

### Other items needed

| Item | Quantity and source |
|---|---|
| RGB LED, Ø10 mm, four leads, common anode | 1 obtained from existing stock, no purchase cost. Manufacturer unknown. |
| ¼ W resistors | 1 each of 200 Ω, 2.2 kΩ and 10 kΩ, plus 3 × 400–470 Ω, one per colour. Generic electronics stock. |
| Supply capacitors | 1 × 100 nF ceramic and 1 × 10 µF electrolytic, both ≥6.3 V. Generic stock. |
| Connections | 1 half-size 83 × 55 mm breadboard, DuPont jumpers, insulating tape, headers if needed and 1 Micro-B USB data cable. Check local stores prices. |
| Self-tapping screws for plastic | 4 each of M2.5 × 5, M3 × 8 countersunk, M2 × 5 and M3 × 10 mm. See [joint schedule](../cad/PLA_assembly.md). |
| Existing controller | 1 Arduino Nano 33 BLE Sense Rev2, exempt under section 7.1 |
| Laboratory supplies | Rectangular 4.5 mL cuvette with cover, pure water and stocks of blackcurrant, orange and pineapple. Cuvettes and test samples are exempt. |

For a replacement, [NTE Electronics NTE30158](https://datasheet.lcsc.com/datasheet/pdf/f47720ec44a5883460e0e3e49fbd32f8.pdf) is a 10 mm diffused common-anode RGB LED with four pins. Verify the pin order, fit and output at the project drive settings. Repeat water and known-dilution checks before transferring any calibration. Obtain new parts through an approved supplier.

### Estimating print cost

The base, lid, optics and cap enclose 96.691, 33.634, 20.460 and 5.427 cm³ respectively, calculated from the closed STL meshes. At [1.24 g/cm³](https://www.filamentive.com/wp-content/uploads/2025/04/rPLA-TDS.pdf), 156.212 cm³ of solid PLA weighs about **194 g**. At [£26.99 per kg](https://www.filamentive.com/product/pla-black-3d-printer-filament/?attribute_weight=1KG), that gives **£5.23**. This is a solid-material estimate. Infill reduces the part mass, while supports, purge and failed prints add consumption. For a specific print, multiply total slicer grams by the local price per kg and divide by 1,000.

[Full manual and numbered sections A1–A9](../docs/manual.md) · [Project home](../README.md)
