# Install Aquarium OS 3.3.16

1. Back up the current Home Assistant configuration.
2. Extract this archive.
3. Replace `custom_components/aquarium_lighting_v2` with the included folder.
4. Restart Home Assistant.
5. Open `sensor.tank_status` and inspect its `colorcast` attributes.

Expected for the previously supplied example: actual `[131, 177, 255]` and intended `[85, 115, 165]` normalize to the same chromaticity, so `matches_intended_color` should be `true`. Brightness remains independently evaluated.
