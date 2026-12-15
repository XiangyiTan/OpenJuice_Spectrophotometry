# Drawings, print files and tools

Extract the [print pack](../cad/print-rgbw.zip) into an empty folder and preserve its directory structure.

![Exploded CAD view of cap, lid, display, optics, circuit and base](../cad/OpenJuice_Exploded.png)

**Figure 1.** Exploded assembly. Use Table A2 for sensor screw length.

Open `cad/OpenJuice_Assembly.scad` in OpenSCAD. Set `explosion` to 0 for the assembled view or 1 to separate the parts. The printable design is `cad/enclosure.scad` with `cad/optical_holder.scad` alongside. Select `part`, render and export STL after changes. See the [layout](../cad/enclosure_layout.png) and [PLA schedule](../cad/PLA_assembly.md).

![Section through inlet, sample pocket and receiver](../cad/enclosure_path_section.png)

**Figure A1.** Optical module in section. Light enters the 15 mm bore at left, crosses the vertical cuvette pocket and reaches the sensor board at right. The supplied lid matches the rotated installation in A3. Source drawing from `cad/enclosure_path_section.png`.

Use a filament printer, slicer, opaque PLA, callipers, deburring tool, matching hand drivers, wire cutters, stripper, multimeter with diode mode and, if fitting headers, soldering equipment. Have a computer with a data USB port, a clean pipette or volumetric glassware and lint-free wipes available.

1. Slice in millimetres at 100% scale. First print `pilot_test.stl` and `cuvette_fit.stl` from `cad/enclosure_parts`. Check the 14.8 mm square pocket with the actual cuvette. It must seat fully and withdraw without force. Check screws in the test piece. Increase `pilot_ratio` from 0.88 if the plastic splits or reduce it if the threads slip. Retest after any adjustment.
2. Print `base.stl`, `lid.stl`, `optics.stl` and `cap.stl` from that directory. Place the base floor, lid exterior and optical feet flat on the bed. Clear the bore and blind holes of support material. Inspect for light leaks and record print settings and material mass.
3. Reserve `rgb_insert.stl` and `white_insert.stl` for separate single-source trials. Each occupies the same inlet. The dual-source drawing specifies estimated positions but supplies no dedicated twin fixture.

[Full manual and numbered sections A1–A9](../docs/manual.md) · [Project home](../README.md)
