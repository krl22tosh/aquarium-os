# Installing Aquarium OS 3.3.14

1. Back up your current Home Assistant configuration and the existing `custom_components/aquarium_lighting_v2` folder.
2. Extract this archive.
3. Replace the existing `custom_components/aquarium_lighting_v2` folder with the one inside `Aquarium_OS_3.3.14`.
4. If you use the supplied dashboard, import `dashboard/Tank_Lighting_Dashboard.yaml` as a dashboard or merge its views into your existing dashboard.
5. Restart Home Assistant and check `sensor.tank_status` for `colorcast`, `phase_transition`, and `rotation_diagnostics`.
6. Verify the ColorCast RGB and brightness on the physical fixture before leaving the aquarium unattended.

The package does not control a heater. The water-temperature entity is read-only. Fluval native effects remain protected from RGB/channel writes.
