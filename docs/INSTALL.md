# Aquarium OS 3.3.14 — Install / Upgrade

1. Back up Home Assistant and the existing `custom_components/aquarium_lighting_v2` folder.
2. Extract the 3.3.14 archive.
3. Replace `custom_components/aquarium_lighting_v2/` with the folder from `Aquarium_OS_3.3.14/custom_components/`.
4. Keep the existing Tank Lighting config entry; do not remove/re-add it.
5. Import `dashboard/Tank_Lighting_Dashboard.yaml` or merge its views into your existing dashboard.
6. Restart Home Assistant.
7. Check `sensor.tank_status` for the new `colorcast`, `phase_transition`, and `rotation_diagnostics` attributes.

Install the optional YAML packages only if you already use those features. The water-temperature sensor remains read-only; this package adds no heater control. Confirm actual fixture behavior after restart before leaving the aquarium unattended.
