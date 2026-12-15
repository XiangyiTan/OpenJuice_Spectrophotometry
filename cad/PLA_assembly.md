# OpenJuice Spectrophotometer PLA assembly

The supplied lid fits the optical module rotated 180° with the sensor towards the USB wall and the LED towards the opposite wall. Viewed from above with USB on the left and the breadboard nearest you, the cuvette opening centre is 43 mm from the left outside edge and 25 mm from the rear outside edge. Reuse the small cap. For the original orientation set `optics_rotated = false` in enclosure.scad and export the lid again.

Use thread-forming screws for thermoplastics, sized by nominal outside thread diameter. Pan-head lengths below are measured under the head. The 90° countersunk screw length includes its head. Check the actual thread diameter and head type when ordering.

| Joint | Qty and screw | Where to insert it | PLA pilot and depth |
|---|---|---|---|
| Main lid | 4 × 3 mm × 10 mm pan head | Through the 3.5 mm lid holes into the corner posts | Ø2.64 × 10 mm |
| Optical module | 4 × 3 mm × 8 mm, 90° countersunk, head Ø6.4 mm maximum | Through the underside of the base into the raised feet of the optics module | Ø2.64 × 7 mm |
| AS7343 | 4 × 2.5 mm × 5 mm pan head | Through the sensor PCB from behind, into the four horizontal standoffs | Ø2.20 × 9 mm |
| OLED | 4 × 2 mm × 5 mm pan head | From inside the lid, through the PCB mounting tabs into the blind bosses | Ø1.76 × 4.6 mm |

The lid is 2.8 mm thick, giving about 7.2 mm engagement. The 3 mm case floor leaves about 5 mm engagement in the optics feet for a flush countersunk head. With a 1.6 mm PCB, engagement is about 3.4 mm for both the AS7343 and OLED. The OLED and sensor faces seat on the standoffs. Tighten by hand until the PCB is seated. Keep the head on the mounting pad and clear of the OLED glass.

All pilots start at 88% of nominal thread diameter. Print the optional pilot_test.stl flat with the same PLA and slicer settings as the enclosure. The two top holes are for the 2 mm and 3 mm screws. The end hole takes the 2.5 mm sensor screw. Try the actual screws before printing the case. If the PLA splits or the threads slip, adjust pilot_ratio in enclosure.scad and re-export.

| Fit | CAD allowance |
|---|---|
| Cuvette body and sleeve | 14.8 mm square pocket, enlarged by 2 mm at each wall from the first print. Try cuvette_fit.stl before printing the full module. |
| Breadboard | 83 × 55 mm nominal, 0.6 mm at each side guide and the far end. USB end seats against the wall |
| LED cartridge | Ø14.3 mm body in the Ø15 mm through-bore, 0.35 mm radial clearance. The flange sets insertion depth. |
| LED bodies | 5 and 10 mm nominal diameters in 5.6 and 10.6 mm bores, 0.3 mm radial clearance |
| Cuvette cover | 19.8 mm square locating lip in 20.6 mm lid opening, 0.4 mm per side |

The case footprint is 103 × 123 mm. The OLED mounts above the breadboard on the lid. The USB opening is 18 mm wide and 12 mm high, centred on the breadboard width. Its lower and upper edges are 9 and 21 mm above the inner floor. Check the plugged-in cable body against those heights.

The Ø15 mm bore runs from the LED inlet through both cuvette-holder walls. The enclosed receiver transitions to a 12.3 × 15.4 mm opening at the PCB. The beam centre is 25 mm above the seat. Fill above 32.5 mm to cover the full height. The bore is wider than the 14.8 mm pocket, so some light may bypass the liquid. Recheck the water blank and a known dilution after changing the optics.

The four AS7343 standoffs locate the board. Orient the two Qwiic connectors to the left and right of the continuous tunnel walls. Check that the PCB sits flat against all four posts and the tunnel rim. Check the LED-off reading under changing room light.
