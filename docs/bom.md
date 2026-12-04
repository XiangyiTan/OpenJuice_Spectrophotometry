# Bill of materials

Original November 2026 DigiKey UK catalogue estimate. Confirm actual invoice prices, supplier approval and delivery charges before submission.

| Item | Part number | Qty | Unit ex VAT | Line ex VAT | Use |
| --- | --- | ---: | ---: | ---: | --- |
| AS7343 breakout | SparkFun SEN-23220 | 1 | £16.53 | £16.53 | Fitted |
| Qwiic cable | SparkFun 17912 | 2 | £1.45 | £2.90 | Fitted |
| Level shifter | SparkFun BOB-12009 | 1 | £2.95 | £2.95 | Unused |
| White LED | Cree C503B-WAN-CBBDB152 | 2 | £0.24 | £0.48 | Baseline and spare |
| OLED | Adafruit 326 | 1 | £12.88 | £12.88 | Fitted |
| Tactile switch | B3F-4055 | 3 | £0.39 | £1.17 | Unused |
| NPN transistor | onsemi 2N3904BU | 2 | £0.21 | £0.42 | Driver and spare |
| **Total** | | | | **£37.33** | |

Estimated £44.80 including VAT and zero delivery, leaving £30.20 before additional costs from the £75 budget. The PO is held separately because it contains personal details.

| Additional item | Qty / specification | Cost status |
| --- | --- | --- |
| Nano 33 BLE Sense Rev2 | 1 | Existing, exempt under brief |
| USB cable and breadboard | 1 each; board nominal 83 × 55 mm | Existing stock |
| Jumper wires | As required | Existing stock |
| Common-anode RGB LED | 1; nominal 10 mm insert, part number unknown | Existing stock |
| White driver resistors | 200 Ω, 2.2 kΩ, 10 kΩ, one each | Existing stock |
| RGB resistors | 3 × 400–470 Ω; two 200 Ω in series per branch acceptable | Confirm fitted |
| Capacitors | 100 nF ceramic and 10 µF electrolytic | Existing stock |
| Opaque PLA | Enclosure, inserts, coupons and iterations | Record mass and charges |
| Screws | 4 each of 3 × 10, 3 × 8 countersunk, 2.5 × 6, 2 × 5 mm | Record actual cost; [schedule](../cad/PLA_assembly.md) |
| Cuvette, water, juice | Course supplies | Excluded under brief |

Reconcile actual total including local materials and failed prints. Keep purchased but unused items visible in expenditure.

## Order references

The original purchased parts were priced through DigiKey UK. Search the exact manufacturer part number if a product link changes. Prices above are historical estimates, not current quotations.

| Manufacturer part | Supplier catalogue |
| --- | --- |
| SEN-23220 | [DigiKey](https://www.digikey.co.uk/en/products/detail/sparkfun-electronics/SEN-23220/26769973) |
| 17912 | [DigiKey](https://www.digikey.co.uk/en/products/detail/sparkfun-electronics/17912/13998112) |
| BOB-12009 | [DigiKey](https://www.digikey.co.uk/en/products/detail/sparkfun-electronics/BOB-12009/5673795) |
| C503B-WAN-CBBDB152 | [DigiKey](https://www.digikey.co.uk/en/products/detail/cree-led/C503B-WAN-CBBDB152/21728379) |
| 326 | [DigiKey](https://www.digikey.co.uk/en/products/detail/adafruit-industries-llc/326/5353680) |
| B3F-4055 | [DigiKey](https://www.digikey.co.uk/en/products/detail/omron-electronics-inc-emc-div/B3F-4055/31799) |
| 2N3904BU | [DigiKey](https://www.digikey.co.uk/en/products/detail/onsemi/2N3904BU/1413) |

For a replication build, omit the unused level shifter and tactile switches. Specify a common-anode RGB LED that fits the chosen insert and operate each die with its own resistor at 3.3 V; the original stock LED has no verified part number. Confirm colour mapping using single-channel capture. The final as-built record must include its dimensions, resistor values and actual procurement costs.
