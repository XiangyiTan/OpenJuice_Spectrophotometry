# Bill of materials and expenditure

**One OpenJuice Spectrophotometer with OLED.** Estimated cost against the £75 allowance is **£41.43**, leaving **£33.57**. Replacing the existing Nano adds £29.30, giving a total of **£70.73**. The existing controller, test samples and cuvettes are exempt under coursework §7.1.

The first four prices come from the 18 November 2026 DigiKey UK request. Other parts use UK catalogue rates checked on 15 December 2026, allocated to quantities consumed. Filament uses the saved slicer rate. Prices exclude delivery and additional VAT. Buying whole packs can cost more.

| Component and supplier | Qty | Unit | Amount |
|---|---:|---:|---:|
| [SparkFun SEN-23220 AS7343 breakout](https://www.digikey.co.uk/en/products/detail/sparkfun-electronics/SEN-23220/26769973) | 1 | £16.53 | £16.53 |
| [Adafruit 326 SSD1306 OLED, 128 × 64](https://www.digikey.co.uk/en/products/detail/adafruit-industries-llc/326/5353680) | 1 | £12.88 | £12.88 |
| [Cree C503B-WAN-CBBDB152 white LED, Ø5 mm](https://www.digikey.co.uk/en/products/detail/cree-led/C503B-WAN-CBBDB152/21728379) | 1 | £0.24 | £0.24 |
| [onsemi 2N3904BU NPN, TO-92](https://www.digikey.co.uk/en/products/detail/onsemi/2N3904BU/1413) for white LED | 1 | £0.21 | £0.21 |
| **Priced electronics** | | | **£29.86** |
| Black PLA, complete P2S plate | 147.73 g | £24.99/kg | £3.69 |
| **Key electronics and printing** | | | **£33.55** |
| 10 mm common-anode RGB LED, [Adafruit 848 price comparison](https://www.digikey.co.uk/en/products/detail/adafruit-industries-llc/848/9770532) | 1 | £7.43/10 | £0.74 |
| 0.25 W resistors, [200 Ω](https://uk.farnell.com/yageo/mfr-25fte52-200r/res-200r-0-25w-axial-metal-film/dp/3952700) and [other values](https://kitronik.co.uk/products/resistor-pack-of-100) | 6 | mixed | £0.09 |
| [100 nF ceramic capacitor](https://kitronik.co.uk/products/3101-100n-capacitor-ceramic-50v-100nf-pack-of-50) | 1 | £1.85/50 | £0.04 |
| [10 µF electrolytic capacitor](https://kitronik.co.uk/products/3102-10u-capacitor-electrolytic-16v-10uf-pack-of-25) | 1 | £0.75/25 | £0.03 |
| [400-point breadboard, 83 × 55 mm](https://uk.farnell.com/c/tools-production-supplies/prototyping-tools-breadboards/solderless-breadboards?total-number-of-tie-points=400tie-points) | 1 | £2.21 | £2.21 |
| [DuPont jumper conductors](https://uk.farnell.com/pro-signal/psg-jrbn40-mf/jumper-ribbon-cable-m-f-dev-eval/dp/2452752) | 16 | £5.20/40 | £2.08 |
| [2.54 mm module header pins](https://kitronik.co.uk/products/4133-straight-single-row-pcb-pin-headers-254mm-36-way) | 10 | £0.27/36 | £0.08 |
| [Insulating tape](https://uk.farnell.com/c/tools-production-supplies/tape/electrical-insulating-tape?brand=tesa&product-range=tesaflex-53948) | 0.50 m | £2.05/25 m | £0.04 |
| [Micro-B USB data lead](https://kitronik.co.uk/products/4154-1m-usb-type-a-to-micro-b-usb-noodle-cable) | 1 | £1.50 | £1.50 |
| [Self-tapping screws, four sizes](https://www.pts-uk.com/products/screws-for-plastics/pozi-pan-polyfix45) | 16 | mixed | £1.07 |
| **Other stock excluding controller** | | | **£7.88** |
| **Estimated cost against allowance** | | | **£41.43** |
| [Arduino Nano 33 BLE Sense Rev2](https://enrgtech.co.uk/product/evaluation-boards-embedded-mcu-dsp/ET23885109/ABX00070) | 1 | £29.30 | £29.30 |
| **Total including controller** | | | **£70.73** |

The RGB LED was unmarked. The white LED and transistor part numbers refer to the order. Check the installed parts when rebuilding. The estimate uses 470 Ω per colour. Use the [assembly schedule](../cad/PLA_assembly.md) for screw lengths and heads. The short and countersunk screw prices use comparable catalogue sizes.

### Selection and laboratory supplies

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

### Print cost from the saved plate

[Download the Bambu Studio P2S print file (.gcode.3mf)](../cad/OpenJuice_p2s.gcode.3mf)

Bambu Studio estimates **147.73 g of black PLA** (48.75 m) and **3 h 52 min** for one plate. At the saved rate, 0.14773 kg × £24.99/kg gives **£3.69** for filament. This excludes electricity, labour and failed prints. The estimate covers the base, lid, optical block, cap, both optional LED inserts and supports. The RGBW assembly leaves the single-source inserts out. Removing them changes the estimate.

Open the saved plate in Bambu Studio to inspect its toolpaths. It targets a **Bambu Lab P2S with a 0.4 mm nozzle**, 0.20 mm layers, two wall loops, 15% sparse infill and automatic tree supports.

**Before printing**, review slicer warning `1000C001` in the saved plate. It flags a bed temperature above the filament profile setting. Use this plate for cost and toolpath reference. Check the actual printer, nozzle, plate and filament profiles, resolve the warning and re-slice the STLs before printing.

[Full manual and numbered sections A1–A9](../docs/manual.md) · [Project home](../README.md)
