# Mechanical assembly

<img src="../docs/photos/interior.jpeg" alt="Open enclosure with half-size breadboard, optical block and taped leads to the lid" width="650">

**Inside the prototype.** The lid and OLED lead are on the left. The Nano is on the half-size breadboard in the centre. The optical module on the right holds the AS7343 at one end and the LEDs at the other. Insulating tape secures the DuPont leads and shields the rear of the emitters to reduce stray light.

![Annotated assembly and fasteners](photos/assembly.png)

Leave USB disconnected. Use the joints in Table A2. Tighten by hand until each part just seats. Avoid loading the OLED glass.

**Table A2. PLA joint schedule. All dimensions in mm. Length includes the countersunk head and excludes pan heads.**

| Joint | Qty | Screw diameter × length | Head and direction | Pilot diameter × depth |
|---|---:|---|---|---|
| Sensor | 4 | M2.5 × 5 | Pan, from rear of board | 2.20 × 9 |
| Optics | 4 | M3 × 8 | 90° countersunk, head ≤6.4 wide, from below | 2.64 × 7 |
| Display | 4 | M2 × 5 | Pan, from inside lid | 1.76 × 4.6 |
| Lid | 4 | M3 × 10 | Pan, from above | 2.64 × 10 |

The M labels follow the drawing and give nominal diameters. Use self-tapping screws directly in the PLA pilots. A 5 mm screw through a 1.6 mm sensor board gives about 3.4 mm engagement. This design suits infrequent opening. For frequent servicing, redesign the bosses and holes to the chosen heat-set insert dimensions and use matching machine screws.

1. Face the AS7343 towards the cuvette. Keep its Qwiic sockets either side of the receiver. Seat the board flush on all four posts and the tunnel rim. Connect the cable and shield the power indicator without covering the detector.
2. Orient the 103 × 123 mm base with USB at left and the breadboard nearest you. Fit the sensor towards USB and the inlet at right. Seat the countersunk heads flush. Check that the pocket centre lies 43 mm from the left and 25 mm from the rear edge.
3. Secure both LED bodies at the inlet. Insulate exposed leads separately, then tape over the backs without obstructing either lens. Aim both into the inlet parallel to the bore. The assembly model puts the RGB centre 3.25 mm below the axis and white 5.75 mm above, with both flange bases 11 mm from the inlet face. Record the actual offsets, immobilise the leads and block ambient light around the pair. These settings require verification with water and a known dilution.
4. Seat the half-size breadboard in its guides with the Nano USB socket facing the 18 × 12 mm opening. Test the USB plug with the Nano at the board edge. Secure the DuPont bundles with insulating tape and leave slack for lifting the lid. Fit the display behind the lid window or blank the window with opaque material. Complete A4 and the initial checks in A5 before closing.
5. Keep wires clear of the optical path, screws and pocket. Fit the lid and check the 19.8 mm locating lip of the small opaque cover in the 20.6 mm opening. Check that insertion leaves the cuvette upright and the cover seated.

**Board compatibility.** The guides accept an 83 × 55 mm breadboard. A full-size breadboard will not fit. An Uno may fit the available space with a different mounting arrangement. Check socket position, lid clearance, logic voltage, pin assignments and firmware support before substituting another board. The documented configuration uses the Nano.

[Full manual and numbered sections A1–A9](../docs/manual.md) · [Project home](../README.md)
