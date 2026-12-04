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

## Required tools and fabrication

- OpenSCAD (for editable models), slicer and FDM printer; opaque PLA.
- Callipers, deburring tool, screwdriver compatible with the fasteners, DMM, breadboard and wire cutters; soldering iron and heat-shrink if repairing leads.

Extract the ZIP, inspect the STLs in the slicer in millimetres, and print the fit/pilot coupons first. Measure the real cuvette and fasteners against the [dimension and screw schedule](PLA_assembly.md). Use opaque material and initially consider 0.2 mm layers, three walls and 20% infill; these are suggested starting settings, not recorded as-built parameters. Follow the printer's PLA settings and inspect light transmission through the printed walls. For modifications open the relevant SCAD file in OpenSCAD, select the appropriate part using its part parameter, render and export STL. Keep the optical axis consistent between parts.

Record printer, material, slicer version, layer height, wall count, infill, print orientation, actual dimensions and subsequent modifications. The physical print exists; final fit and these records are pending. Continue with [assembly](../docs/assembly.md).
