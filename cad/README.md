# Mechanical enclosure

Download the [complete printable pack](enclosure_print_pack.zip). It contains eight STL exports, both OpenSCAD sources, dimensions, screw schedule and CAD renders.

![Enclosure layout](enclosure_layout.png)

- [enclosure.scad](enclosure.scad) — case, lid, optics, mount, cap and test coupons.
- [optical_holder.scad](optical_holder.scad) — LED cartridge geometry.
- [Dimensions and PLA screw schedule](PLA_assembly.md).

| Parameter | CAD nominal |
| --- | --- |
| Case footprint | 103 × 123 mm |
| Breadboard envelope | 83 × 55 mm |
| Cuvette pocket | 14.8 × 14.8 mm |
| Circular aperture | 10 mm |
| Beam centre | 25 mm above seat |
| LED insert bores | 5.6 / 10.6 mm |
| USB opening | 18 × 12 mm |
| Wall / floor / lid | 2.4 / 3 / 2.8 mm |

The white and RGB inserts share an optical axis. The receiver funnel seats against the sensor board. Cuvette optical path length is distinct from the outer body dimensions. Record real printed measurements, material, slicer settings and any fit adjustments.

![Optical path section](enclosure_path_section.png)

![Sensor mounting detail](enclosure_sensor_detail.png)
