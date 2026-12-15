# Quick guide for the operator

<img src="photos/blackcurrant.jpeg" width="520" alt="White light illuminating blackcurrant juice with the small cover removed">

*The cover was removed to show white light passing through the blackcurrant sample. Replace it before taking any measurement. Discard readings made with the cover off.*

**Before starting**, use the computer configured in the [setup guide](../dashboard/README.md). Use only blackcurrant drink, orange juice or pineapple juice at 10–100% stock. Never drink a test sample. Prepare each cell away from the instrument. Fill only to **4.0 mL** in a 4.5 mL cell. Leave 0.5 mL of headspace, cap the cell and wipe it dry. A 30% result means 30 mL of stock per 100 mL of final mixture.

1. Put the instrument on a dry, level bench. Plug it into the computer and launch the dashboard. Check **Connect**. Start **New CSV**, stop **Live** and check **Sequential RGBW**, **RGB 8x / W 1x** and **55.6 ms**.
2. Fill the clear cell to its 4.0 mL line with the supplied DI water away from the instrument. Fit its cap and wipe it dry. Insert it with the mark facing the same way each time. Fit the small light cover. Choose five **Water scans** and press **Set water blank**. Wait for completion.
3. For an immediate estimate, select **Auto detect**. Remove the small cover. Pinch the exposed upper sides of the cell between thumb and forefinger and lift straight up. Wait for **Empty detected**. Fit a dry, capped sample cell and replace the cover. Keep still through the three-second settling period and three scans until the sound. Read the juice name and estimated percentage on the computer or display. Only use the three calibrated juices. The reading gives no information about freshness or fitness to drink.
4. If nothing appears after one minute, stop detection. Check the cover and seating. Restart detection and retry once from the empty prompt. If that fails, log “no automatic result”, stop detection and save a manual scan for the analyst. See [troubleshooting](troubleshooting.md). Ask the analyst to check any “range limit” message.
5. For a known test, enter the true juice, percentage and preparation ID. Choose **Store result**, including for a wrong prediction. For an unknown, record the display separately and use **Discard** to avoid inventing a true label. Stored tests appear under **Results** and in `openjuice_data/detection_results`. Wait for the empty prompt between samples.
6. To save raw measurements for the report model, stop detection and allow the current exposure to finish. Enter the sample ID, then press **Repeat 10**. Keep the cell still until the sound. **Capture** saves one scan. Automatic estimates use a separate history and do not populate this file. Give the raw CSV to the analyst for A6.
7. Press **Stop**, disconnect, unplug USB and remove the cell. Clean the cell away from the instrument. Keep liquids out of the enclosure. It has no verified liquid seal.

**If liquid spills**, stop and keep the device upright. Disconnect USB from a dry point if safe. Follow the [spill response](troubleshooting.md#spill-response) before cleaning or reconnecting.

[Full manual and numbered sections A1–A9](../docs/manual.md) · [Project home](../README.md)
