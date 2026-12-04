# Troubleshooting

| Symptom | Check / resolution |
| --- | --- |
| Nano 5 V pin reads zero | VUSB is disconnected by default; use 3.3 V. |
| I²C device missing | Check ground, 3.3 V, A4/SDA and A5/SCL; expected 0x39 and 0x3C/0x3D. |
| White LED off | Check D6, diode polarity, 200 Ω resistor and transistor base/emitter/collector. |
| RGB complementary colours | Common anode at 3.3 V, separate resistors on D9/D10/D11; LOW illuminates. |
| PC connection fails | Close Serial Monitor, refresh COM ports, check matching firmware/dashboard protocol v2 and pyserial. |
| SAT | Lower gain and reblank; check optical bypass around cuvette. |
| LOW | Check source spectrum, alignment and fill; raise gain only if blank has headroom. |
| Dark varies with room light | Check cap, material opacity, funnel seating and OLED shielding. |
| Calibrated spectrum missing | Set corresponding water blank at same gain; weak/clipped bands are omitted. |
| Reinsertion changes readings | Wipe optical faces, maintain orientation and check seating. |
| Print fit failure | Test fit/pilot coupons and adjust CAD tolerances; avoid forcing cuvette. |
