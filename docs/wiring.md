# Electrical assembly

Use the [labelled photograph](photos/interior.png) to locate the components and the [original photograph](photos/interior.jpeg) to trace the cables. Use the diagram below for continuity checks before applying power.

Wire Figure A2 with power disconnected. Check the [Nano pinout](https://docs.arduino.cc/resources/pinouts/ABX00069-full-pinout.pdf), [SparkFun breakout](https://docs.sparkfun.com/SparkFun_Spectral_Sensor_Breakout_AS7343_Qwiic/hardware_overview/) and [2N3904 package drawing](https://www.onsemi.com/pdf/datasheet/2n3904-d.pdf) against the actual parts.

![Nano, I²C modules, active-low RGB branches and transistor-switched white LED](OpenJuice_Wiring.png)

**Figure A2.** Shared 3.3 V supply, I²C bus and independent illumination circuits. D6 drives the white LED transistor. D9–D11 sink current for red, green and blue respectively. [Editable SVG](OpenJuice_Wiring.svg) · [Full-size PNG](OpenJuice_Wiring.png) · [CERN-OHL-P-2.0](licensing.md).

1. Connect Nano 3V3 to the positive rail and GND to the return. Check for split breadboard rails. Leave VUSB disconnected. Connect both modules to the same ground and 3.3 V supply, using VIN on the display. Join SDA to A4 and SCL to A5 on both modules. Keep the sensor's own illuminator off.
2. Fit the 100 nF and 10 µF capacitors in parallel across the rails near the driver, electrolytic positive to 3.3 V. Connect 3.3 V through 200 Ω to the white anode, its cathode to the transistor collector and the emitter to ground. Connect D6 via 2.2 kΩ to the base and 10 kΩ from base to ground. D6 high enables white.
3. Identify the common anode and colours with the meter before connection. Tie the common anode to 3.3 V. Give each cathode its own 400–470 Ω series resistor to its assigned pin. Two 200 Ω resistors in series give 400 Ω. Low enables the colour. Insulate bare leads and verify no short between the rails.

[Full manual and numbered sections A1–A9](../docs/manual.md) · [Project home](../README.md)
