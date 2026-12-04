# Coursework report outline

The brief allows 2,000 words excluding appendices. The suggested allocation below is a planning guide. Use a concise abstract if included in the chosen format, and check the final main-text word count.

| Section | Target | Before prototyping | After prototyping |
| --- | ---: | --- | --- |
| Introduction | 150 words | Define the application, two measurement targets and project constraints. | Align the scope with the juices and concentrations actually tested. |
| Scientific explanation | 250 words | Explain illumination, band selection, detection, blank correction, transmission and Beer–Lambert assumptions. | Tie the theory to the observed effects of scattering, bandwidth and stray light. |
| Design and justification | 700 words | Compare grating/camera and multispectral approaches. Draft the system architecture, usability design and budget. | Replace proposed dimensions and settings with the as-built values. Explain revisions and show the final BOM. |
| Evaluation | 800 words | Write the proposed comparison, controls, metrics and data split. | Add results, repeatability, uncertainty, reference comparison and improvements prioritised by the evidence. |
| Conclusion | 100 words | Leave space for the outcome. | State the measured performance, limits and next step. |
| Documentation appendix | Outside cap | Start the wiring and assembly documentation and establish a repository structure. | Include the complete instructions and link the timestamped CAD and code revision. |

## Introduction draft

This project develops a low-cost transmission spectrophotometer for small fruit juice samples. The device is designed to identify the juice type and estimate the volume fraction of juice diluted in water. A removable cuvette supports repeatable positioning and keeps the sample away from the electronics. The design combines a multispectral detector with a simple user interface and raw-data logging so that measurements can be compared with a laboratory spectrophotometer.

## Scientific explanation draft

A white LED illuminates the cuvette. The AS7343 measures the light reaching its detector through multiple filters, each covering a finite wavelength band. For band i, the dark-corrected transmittance is (Sᵢ − Dᵢ)/(Bᵢ − Dᵢ), where Sᵢ is the juice reading, Bᵢ the water blank and Dᵢ the LED-off reading. Apparent band absorbance is −log₁₀ of that ratio. The Beer–Lambert law motivates a concentration calibration where the sample is sufficiently homogeneous and attenuation is predominantly due to absorption. Fruit pulp and turbidity can redirect light away from the receiver, and each channel combines a range of wavelengths. The calibration therefore uses independently prepared dilutions, with limitations assessed against measured repeatability and reference data.

[AS7343 datasheet](https://look.ams-osram.com/m/5f2d27fff9a874d2/original/AS7343-DS001046.pdf)

## Device design draft

The prototype uses an Arduino Nano 33 BLE Sense Rev2, AS7343 filtered photodiode array and a 128 × 64 monochrome OLED. The common 3.3 V I²C bus connects the sensor and display without a level shifter. An NPN transistor switches the white LED through a 200 Ω resistor, while the common-anode RGB source provides separately controlled narrowband illumination. Each measurement records an LED-off frame and an illuminated frame. A PC dashboard requests acquisitions and labels the raw counts with source, exposure, sample ID and blank reference. A 3D-printed enclosure aligns the interchangeable LED cartridge, removable cuvette and detector, with a 10 mm optical aperture and capped sample sleeve.

Unlike a slit-and-grating configuration, the filtered detector is compact and eliminates camera pixel-to-wavelength calibration, at the cost of broad overlapping spectral bands and limited wavelength resolution. Compare the two illumination methods on matched samples to establish whether sequential RGB adds useful predictive information. The design is intended to use inexpensive components and commercially available development boards. The costed electronics estimate is £37.33 ex VAT; reconcile actual material and fabrication costs before submission.

The final report must replace provisional statements with measured as-built parameters, actual costs, photos, calibration curves, prediction metrics, uncertainty and a reference spectrophotometer comparison. The full instructions are maintained in the repository and must be included in the report appendix.
