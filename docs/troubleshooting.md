# Troubleshooting and recovery

Disconnect USB before changing connections. Never connect a 5 V signal to Nano GPIO or work on wet electronics. Start with the simplest check; repeat the corresponding test before moving on.

| Symptom | Diagnostic check | Corrective action / success condition |
| --- | --- | --- |
| No power | Use USB data cable; measure Nano 3V3 to GND with DMM | Expect approximately 3.3 V. Disconnect peripherals if rail is low; reconnect individually with power off. |
| 5 V pin reads zero | Check board type and VUSB solder bridge | Normal for unbridged Nano; use 3V3, not VIN or GPIO as supply. Do not bridge VUSB for this build. |
| Missing I²C module | Run I²C scan; expect AS7343 0x39 and OLED 0x3C/0x3D | Check common ground, A4 SDA, A5 SCL, 3V3 at module and connector repair. Swap in known good cable. |
| White LED off | During white scan measure D6 and base drive; check LED with DMM diode mode while disconnected | D6 high during illumination; correct LED polarity, 200 Ω resistor and transistor pinout. |
| RGB wrong colour or always on | Select individual R/G/B scans and observe actual colour | Confirm common anode, separate resistors and active-low control. Correct mapping D9 red, D10 green, D11 blue. |
| OLED blank / flicker | Check power at VIN, I²C address and matching firmware | Reseat repaired cable; upload protocol-v2 firmware; display should hold last frame. Monochrome is normal. |
| COM port absent | Check OS device list and cable | Use USB data cable; select correct Nano board and port in IDE. |
| Port busy / no data | Close Serial Monitor and other serial apps; check matching firmware and dashboard | Reconnect and wait for a complete scan; reblank. |
| Only synthetic readings | Check Demo mode | Connect actual instrument; Demo cannot write measurement CSV rows. |
| SAT | Raw counts near ≥98% full scale | Reduce gain, apply, establish new water blank; confirm relevant bands are unsaturated. |
| LOW / gaps in absorbance | Compare corrected water and sample signals; minimum 10 counts | Check active source, alignment, fill and gain. Increase gain only with water headroom; omit inherently weak bands. |
| Ambient-dependent dark | Capture with lid closed under different room lighting | Check cap overlap, funnel seating, opaque material and indicator/OLED leakage; repeat dark check. |
| Water T not close to one | Repeat water capture against current reference | Check cuvette orientation, bubbles, fingerprints, reference settings and LED stability; reblank after fixing. |
| Negative absorbance | Check T >1 and repeat reference | Do not clip automatically; investigate drift, sample geometry and noise. |
| Reference unavailable | Check source, gain, CSV and connection changes | Stop Live and Set water blank for selected illumination. |
| Reinsertion changes counts | Compare stationary vs repositioned water scans | Mark orientation, clean faces, remove bubbles and check seating. |
| RGB scan incomplete | Stop or disconnect during group acquisition | Allow capture to finish; verify three source rows share capture ID. Retake incomplete groups. |
| CSV not saved | Check chosen file, permissions and real connection | Select New CSV in writable directory, capture once and inspect file; reblank. |
| Cuvette or fastener does not fit | Measure actual parts and printed coupons | Adjust CAD tolerance and reprint affected part; never force glass/plastic cuvette. |
| Liquid enters case | Disconnect USB | Remove cuvette, dry and inspect; do not power until safe. |

If unresolved, record symptom, firmware commit, board IDs, supply voltage, gain, source, raw CSV and photographs before seeking support. Preserve failed measurements separately rather than silently deleting them.
