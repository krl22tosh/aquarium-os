# Installing Aquarium OS 3.3.12

1. Make a Home Assistant backup before replacing the integration or packages.
2. Copy `custom_components/aquarium_lighting_v2` into `/config/custom_components/`, replacing the existing folder.
3. Copy `packages/aquarium_os_care.yaml` into `/config/packages/`. Confirm Home Assistant is configured to load packages.
4. Import `dashboard/Tank_Lighting_Dashboard.yaml` as a new dashboard or merge its views into your existing dashboard.
5. Restart Home Assistant and check Configuration validation/logs before using Feeding or Maintenance.
6. Verify `switch.aquariumfilter` is the correct master filter switch and that turning it off also pauses the integrated aeration.
7. Test Maintenance Mode while present: confirm the filter is off, Glowrium white viewing light is on, other Glowrium channels and ColorCast are off, and finish restores filtration and the previous schedule state.
8. Verify the water sensor `sensor.aquarium_glowrium_water_temperature` is available. Temperature controls are intentionally absent; thresholds are editable warning preferences only.

Feeding Mode defaults to a 5-minute pause and permits 1–15 minutes. Because aeration pauses with the canister filter, remain present and use the shortest practical pause. A filter switch state is not a flow sensor and does not prove water flow.
