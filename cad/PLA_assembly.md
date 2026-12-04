# OpenJuice PLA assembly

Use thread-forming screws for thermoplastics, sized by nominal outside thread diameter. Pan-head lengths below are measured under the head. The 90° countersunk screw length includes its head. Check the actual thread diameter and head type when ordering.

| Joint | Qty and screw | Where to insert it | PLA pilot and depth |
|---|---|---|---|
| Main lid | 4 × 3 mm × 10 mm pan head | Through the 3.5 mm lid holes into the corner posts | Ø2.64 × 10 mm |
| Optical module | 4 × 3 mm × 8 mm, 90° countersunk, head Ø6.4 mm maximum | Through the underside of the base into the raised feet of the optics module | Ø2.64 × 7 mm |
| AS7343 | 4 × 2.5 mm × 6 mm pan head | Through the sensor PCB from behind, into the four horizontal standoffs | Ø2.20 × 9 mm |
| OLED | 4 × 2 mm × 5 mm pan head | From inside the lid, through the PCB mounting tabs into the blind bosses | Ø1.76 × 4.6 mm |

The lid is 2.8 mm thick, giving about 7.2 mm engagement. The 3 mm case floor leaves about 5 mm engagement in the optics feet for a flush countersunk head. With a 1.6 mm PCB, engagement is about 4.4 mm for the AS7343 and 3.4 mm for the OLED. The OLED and sensor faces seat on the standoffs. Tighten by hand until the PCB is seated. Keep the head on the mounting pad and clear of the OLED glass.

All pilots start at 88% of nominal thread diameter. Print the optional pilot_test.stl flat with the same PLA and slicer settings as the enclosure. The two top holes are for the 2 mm and 3 mm screws. The end hole takes the 2.5 mm sensor screw. Try the actual screws before printing the case. If the PLA splits or the threads slip, adjust pilot_ratio in enclosure.scad and re-export.

| Fit | CAD allowance |
|---|---|
| Cuvette body and sleeve | 14.8 mm square pocket, enlarged by 2 mm at each wall from the first print. Try cuvette_fit.stl before printing the full module. |
| Breadboard | 83 × 55 mm nominal, 0.6 mm at each side guide and the far end. USB end seats against the wall |
| LED cartridge | Ø15 mm body in Ø15.7 mm socket, 0.35 mm radial and 0.4 mm axial clearance behind the flange stop |
| LED bodies | 5 and 10 mm nominal diameters in 5.6 and 10.6 mm bores, 0.3 mm radial clearance |
| Cuvette cover | 19.8 mm square locating lip in 20.6 mm lid opening, 0.4 mm per side |

The case footprint is 103 × 123 mm. The OLED mounts above the breadboard on the lid. The USB opening is 18 mm wide and 12 mm high, centred on the breadboard width. Its lower and upper edges are 9 and 21 mm above the inner floor. Check the plugged-in cable body against those heights.

Both LED inserts have a 10 mm exit. The light path through both cuvette walls is 10 mm in diameter, centred 25 mm above the seat, and widens to the 12.3 × 15.4 mm funnel mouth. Fill above 30 mm to cover the full aperture.

The funnel rim and the four AS7343 standoffs share one seating plane to close the optical path. Verify the board seats evenly on the standoffs before tightening. A dark reading under changing room light checks the assembled seal.
