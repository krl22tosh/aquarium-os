# Aquarium OS 3.3.15 installation

1. Back up your Home Assistant configuration and existing `custom_components/aquarium_lighting_v2` folder.
2. Copy the included `custom_components/aquarium_lighting_v2` folder into Home Assistant's `custom_components` directory, replacing the previous integration folder.
3. Restart Home Assistant.
4. Inspect `sensor.tank_status` during Sunset and Early Night. Fluval `commanded_channels` should reach all zero; `confirmed_off` becomes true when the reported channel entities also show zero.

The package preserves configured schedules, moonlight levels, Glowrium settings, and Fluval native-effect protections.
