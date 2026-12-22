# Aquarium OS 3.3.18 upgrade

1. Back up Home Assistant.
2. Replace `custom_components/aquarium_lighting_v2` with the folder in this release.
3. If you use packages, copy the updated `packages/aquarium_os_care.yaml` over the existing care package.
4. Import `dashboard/Tank_Lighting_Dashboard.yaml` or merge its new Care, Water Quality, Settings Backup, and Live Spectrum cards into your dashboard.
5. Confirm Mushroom and ApexCharts Card are installed through HACS → Frontend, then restart Home Assistant and refresh the browser.

Water-test history starts when valid numeric test values are entered and logged after installation. Temperature alerts and care reminders are advisory; they do not control heaters or filtration. Reminders can be disabled and intervals adjusted on the Care dashboard.

For settings restore, copy `settings_backup_json` from `sensor.tank_status`, then use Developer Tools → Actions to call `aquarium_lighting_v2.import_settings` with a `settings` field containing that JSON as a string.
