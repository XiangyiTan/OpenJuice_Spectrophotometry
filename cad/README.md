# OpenJuice Spectrophotometer drawings, print files and tools

Extract the [print pack](../cad/print-rgbw.zip) into an empty folder and preserve its directory structure.

![Exploded CAD view of cap, lid, display, optics, circuit and base](../docs/photos/assembly.png)

**Figure 1.** Annotated assembly. Green arrows show where parts fit. Orange lines indicate connections. Use the [wiring guide](../docs/wiring.md) for the electrical pin assignments.

Open [`cad/OpenJuice_Assembly.scad`](../cad/OpenJuice_Assembly.scad) in OpenSCAD. Set `explosion` to 0 for the assembled view or 1 to separate the parts. The printable design is [`cad/enclosure.scad`](../cad/enclosure.scad) with [`cad/optical_holder.scad`](../cad/optical_holder.scad) alongside. Select `part`, render and export STL after changes. See the [layout](../cad/enclosure_layout.png) and [PLA schedule](../cad/PLA_assembly.md).

![Section through inlet, sample pocket and receiver](../cad/enclosure_path_section.png)

**Figure A1.** [Optical section](../cad/enclosure_path_section.png) (report Fig. B.3, CERN-OHL-P-2.0). The inlet is at left in this view. The arrows show successive exposures through the 15 mm bore, centred 25 mm above the seat. LED heights are illustrative. For mounting, follow the [assembly model and instructions](../docs/assembly.md), with the RGB centre below the axis and white above.

Use a filament printer, slicer, opaque PLA, callipers, deburring tool, matching hand drivers, wire cutters, stripper, multimeter with diode mode and, if fitting headers, soldering equipment. Have a computer with a data USB port, a pipette capable of 0.1 mL increments or a small graduated syringe and lint-free wipes available.

### Printer and plate layout

**Before printing**, review slicer warning `1000C001` in the saved plate. It flags a bed temperature above the filament profile setting. Use this plate for cost and toolpath reference. Check the actual printer, nozzle, plate and filament profiles, resolve the warning and re-slice the STLs before printing.

The prototype used a **Bambu Lab P2S with a 0.4 mm nozzle**. See the [saved plate](../cad/OpenJuice_p2s.gcode.3mf) for the recorded 0.20 mm layers, two walls, 15% infill and automatic tree supports. It includes both optional inserts. See the [itemised cost](../docs/bom.md). Choose opaque black PLA to limit light leakage and internal reflections. Opaque black PLA+ or PETG are alternatives to test with the matching material profile. Check fit and dark readings again after a material change.

The largest footprint is 103 × 123 mm, small enough for many desktop FDM printers. Auto-arrange the four parts on the P2S plate at full scale. For an A1 mini, start with the base and cap on one plate and the lid and optics on a second. Check [build area](https://www.print3dd.com/wp-content/uploads/2025/12/Brochure_Bambu-Lab_2025_compressed.pdf), brim and clearance in the slicer. Use an extra plate if needed. Scaling the parts would change the screw and cuvette fits.

### Print and check

1. Slice in millimetres at 100% scale. First print `pilot_test.stl` and `cuvette_fit.stl` from `cad/enclosure_parts`. Check the 14.8 mm square pocket with the actual cuvette. It must seat fully and withdraw without force. Check screws in the test piece. Increase `pilot_ratio` from 0.88 if the plastic splits or reduce it if the threads slip. Retest after any adjustment.
2. Print `base.stl`, `lid.stl`, `optics.stl` and `cap.stl` from that directory. Place the base floor, lid exterior and optical feet flat on the bed. Clear the bore and blind holes of support material. Inspect for light leaks and record print settings and material mass.
3. Reserve `rgb_insert.stl` and `white_insert.stl` for separate single-source trials. Each occupies the same inlet. The dual-source drawing specifies estimated positions but supplies no dedicated twin fixture.

[Full manual and numbered sections A1–A9](../docs/manual.md) · [Project home](../README.md)
