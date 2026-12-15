# Build record and final checks

The [manual](manual.md) documents the pictured Nano build. These distinctions matter when reproducing it.

| Confirmed by the builder | Check on a replica |
|---|---|
| Unmarked 10 mm four-pin common-anode RGB LED, 5 mm white LED and one NPN | Measure the fitted resistors and LED offsets. The CAD positions are estimates. |
| 4.5 mL rectangular cuvette with 4.0 mL sample | Verify external dimensions, path length, fit, fill height and orientation. |
| Bambu Lab P2S, 0.4 mm nozzle, 0.20 mm layers, 15% infill and self-tapping screws | The [saved plate](../cad/OpenJuice_p2s.gcode.3mf) estimates 147.73 g and £3.69. Check actual consumption. Record any changes to the pilots. |
| Insulating tape on DuPont leads and LED backs | Check for movement and repeat dark and water measurements. |

## Release checks

- Verify the [itemised estimate](bom.md) against the actual build. Record additional costs, cable count and print usage.
- Keep the build ID, commissioning measurements, instrument settings, references and known sample results. Record user trials separately from software checks.
- Verify the [source and V5 evidence](reproduce.md) in a clean directory. Test the three task links from the project homepage without signing in.
- Read the [licence scope](licensing.md) and preserve third-party notices. For coursework report enquiries, [contact the author](performance-report.md#coursework-report).
