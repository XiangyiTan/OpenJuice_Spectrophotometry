# Assembly

Tools: 3D printer with opaque PLA, slicer, callipers, screwdriver, breadboard, wire, DMM, soldering iron and heat-shrink for lead repairs, USB data cable.

![Enclosure assembly layout](../cad/enclosure_layout.png)

1. Consult [dimensions and tools](../cad/README.md) and print the parts from the [print pack](../cad/enclosure_print_pack.zip). Test the cuvette fit and screw pilot coupons before a reprint. Remove burrs and check free insertion and cap seating.
2. Disconnect USB. Wire the breadboard following [wiring](wiring.md), insulate any exposed or unused leads, then power briefly and verify approximately 3.3 V and I²C addresses (0x39 sensor, 0x3C/0x3D if OLED fitted). Disconnect USB again before mounting.
3. Fasten the optics module to the base using four countersunk screws. Fit the AS7343 on its standoffs, facing the cuvette, with the funnel seated evenly. Avoid obstructing the optical aperture.
4. Put the LED in the matching cartridge, seat its flange and secure leads. The source and detector should face each other through the sample.
5. Fit the breadboard in its guides and check USB access.
6. If using an OLED, fasten it behind the lid window; otherwise cover the aperture with opaque material. Route wires away from the cuvette and close the lid. Use the [screw schedule](../cad/PLA_assembly.md).
7. Power on and [install the software](../dashboard/README.md). Select each installed source individually and check the correct LED colour, OLED status (if fitted) and PC acquisition. With the lid closed, verify repeatable dark readings under varying room lighting using the [calibration procedure](calibration.md).
8. Fill and cap the cuvette outside the case, wipe dry, insert it and close the cover. Keep liquid away from electronics; the printed base is not verified leakproof. Disconnect USB if a spill occurs.

Actual photographs to add: wired open enclosure, optical alignment close-up, completed instrument. Record fasteners, print settings and fitted resistor values.

![Sensor mounting detail](../cad/enclosure_sensor_detail.png)

![Optical path section](../cad/enclosure_path_section.png)

Do not proceed to calibration if the cuvette is loose, the cap cannot close, the LED is misaligned or a cable obstructs the beam. Record and correct the fault first.
