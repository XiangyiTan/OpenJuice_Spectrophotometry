# Mechanical assembly

![Exploded assembly](../cad/OpenJuice_Exploded.png)

> **Photo 2 pending** — LED restraint and sensor alignment with a millimetre scale. Suggested file `docs/photos/02-assembly.jpg`.

Leave USB disconnected. Use the joints in Table A2. Tighten by hand until each part just seats. Avoid loading the OLED glass.

**Table A2. PLA joint schedule. All dimensions in mm. Length includes the countersunk head and excludes pan heads.**

| Joint | Qty | Screw diameter × length | Head and direction | Pilot diameter × depth |
|---|---:|---|---|---|
| Sensor | 4 | 2.5 × 6 | Pan, from rear of board | 2.20 × 9 |
| Optics | 4 | 3 × 8 | 90° countersunk, head ≤6.4 wide, from below | 2.64 × 7 |
| Display | 4 | 2 × 5 | Pan, from inside lid | 1.76 × 4.6 |
| Lid | 4 | 3 × 10 | Pan, from above | 2.64 × 10 |

Figure 1 labels the sensor screws 2.5 × 5 mm. Table A2 follows the assembly CAD and PLA schedule. A 1.6 mm board leaves 4.4 mm engagement with the 6 mm screw and 3.4 mm with the illustrated screw. Verify the fitted length before tightening.

1. Face the AS7343 towards the cuvette. Keep its Qwiic sockets either side of the receiver. Seat the board flush on all four posts and the tunnel rim. Connect the cable and shield the power indicator without covering the detector.
2. Orient the 103 × 123 mm base with USB at left and the breadboard nearest you. Fit the sensor towards USB and the inlet at right. Seat the countersunk heads flush. Check that the pocket centre lies 43 mm from the left and 25 mm from the rear edge.
3. For a repeatable starting geometry, restrain the LEDs externally with an insulating clamp. Aim both into the inlet parallel to the bore. The assembly model puts the RGB centre 3.25 mm below the axis and white 5.75 mm above, with both flange bases 11 mm from the inlet face. Record the actual offsets, immobilise the leads and block ambient light around the pair. These settings require verification with water and a known dilution.
4. Seat the board in its guides with the Nano USB socket facing the 18 × 12 mm opening. Fit the display behind the lid window or blank the window with opaque material. Complete A4 and the initial checks in A5 before closing.
5. Keep wires clear of the optical path, screws and pocket. Fit the lid and check the 19.8 mm locating lip of the small opaque cover in the 20.6 mm opening. Check that insertion leaves the cuvette upright and the cover seated.

[Full manual and numbered sections A1–A9](../docs/manual.md) · [Project home](../README.md)
