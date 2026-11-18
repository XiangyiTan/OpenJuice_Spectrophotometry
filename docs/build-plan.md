# Build and evaluation plan

## While the parts are in transit

- [ ] Confirm which Uno and USB data cable are available.
- [ ] Obtain a course cuvette and measure its outside width, depth and usable window height. Confirm caps, pipettes or graduated measuring equipment, and black filament availability.
- [ ] Sketch the cuvette holder, LED seat, adjustable sensor slot, overlapping lid and dry electronics bay. Keep the emitter and receiver mounts adjustable for the pilot.
- [ ] Arrange reference spectrophotometer access and confirm the sample volume and cuvettes it accepts.
- [ ] Define CSV fields and prepare the sample manifest. Record sample ID, juice type, brand or lot, nominal juice fraction, independent preparation ID, replicate and measurement order.
- [ ] Draft the report introduction, scientific method and provisional design justification. Record decisions and source links as the design evolves.

## When the parts arrive

1. Power the Uno from USB. Wire the AS7343 and level shifter first. Run SparkFun's basic example and record channel outputs. Then connect the OLED and verify the two modules together.
2. Add both buttons and the transistor driver. Check the LED switches off during dark readings. Bring up the blank and measure states before adding any prediction model.
3. Assemble a temporary dark fixture. With fixed gain and integration time, compare dark readings, water blanks and the darkest juice. Check for clipping and readings near the dark floor. Repeat water blanks over time and after removing and reinserting the cuvette. Adjust alignment or integration time before fixing the geometry.
4. Freeze the optical geometry and acquisition settings. Print the final enclosure and run the same checks with the lid and spill tray installed. Keep photos and record changes against the wiring and CAD revisions.
5. Collect the dilution dataset and benchmark matched samples on the lab instrument. Train simple models for juice type and concentration, then evaluate them on held-out preparations. Connect the calibrated predictions to the OLED and validate the full user workflow.

## Acquisition and evaluation

Log timestamp, measurement and preparation IDs, device and firmware revision, sensor gain and integration time, LED-off counts, LED-on counts, blank ID and quality flags. Keep the same settings within each blank and sample comparison. Keep repeated readings from one preparation together when splitting development and test data.

Start the pilot with apple, orange and pineapple and a nominal 0%, 20%, 40%, 60%, 80% and 100% v/v series, where 0% is the common water blank. Add independent preparations and randomise sample measurement order. Specify the supported juices and dilutions based on the pilot. Use a confusion matrix and accuracy for type, absolute error in percentage points for dilution, and repeatability for blanks and sample reinsertion. Track saturation, dark-floor failures and likely causes. Include a water blank at intervals to check drift.
