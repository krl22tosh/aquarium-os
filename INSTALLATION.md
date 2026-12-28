# Aquarium OS installation and upgrade guide

## What Aquarium OS provides
Aquarium OS is a Home Assistant-oriented collection of aquarium lighting integration code, dashboards, optional YAML packages and documentation. The standalone repository's current README is labelled 3.3.18. The integration domain is aquarium_lighting_v2.

The integration coordinates a daily photoperiod, lighting profiles, local simulated tank weather, moonlight, Fluval native effects, Glowrium channels and ColorCast accent lighting. Optional packages add care reminders/water-test trend helpers, an AI camera observer, and Jellyfin playback lighting. Optional packages are not required for the core lighting integration.

## Before installation
- Back up Home Assistant.
- Back up the existing custom_components/aquarium_lighting_v2 directory.
- Record the current integration version and existing config entry.
- Confirm the physical fixture entities and their mapping.
- Install HACS frontend dependencies used by the dashboard: Mushroom and ApexCharts Card.
- Read the release notes for the version you intend to install.

## Install the standalone 3.3.18 release
1. Download or clone this repository.
2. Copy custom_components/aquarium_lighting_v2 into Home Assistant config/custom_components/aquarium_lighting_v2, replacing the code files while preserving your backup.
3. Keep the existing Aquarium Lighting config entry. Do not remove/re-add it as a routine upgrade.
4. Import dashboard/Tank_Lighting_Dashboard.yaml as a Lovelace dashboard, or merge its views into your existing dashboard.
5. If using packages, copy only the package files you want into your configured packages directory. Ensure packages are enabled in configuration.yaml.
6. Restart Home Assistant and refresh the browser.
7. Check sensor.tank_status and verify each fixture's availability, mappings, schedule and current phase.
8. Observe actual fixture behavior before leaving the aquarium unattended.

The release-specific guide docs/INSTALL_3.3.18.md says the optional care package can be copied as packages/aquarium_os_care.yaml and the dashboard includes Care, Water Quality, Settings Backup and Live Spectrum cards. Water-test trend history begins only after valid values are entered and logged.

## Optional packages
- aquarium_os_care.yaml: care reminders and water-test trend helpers; advisory only.
- aquarium_ai_observer.yaml: requires LLM Vision and a configured image-capable provider/model. It inspects a still image, not a video stream. Its output is advisory and must not be treated as a diagnosis or a lighting controller.
- jellyfin_entertainment_lighting.yaml: optional playback-aware room lighting and an aquarium accent. The README says the aquarium accent defaults OFF and does not control Fluval, Glowrium, photoperiod, filter or air pump.

Copy only packages whose dependencies you have installed and whose behavior you want. Check entity IDs in each package against your actual Home Assistant installation before enabling.

## Safety boundaries
The integration controls lighting only. Water-temperature readings and care reminders are informational; they do not control heaters or filtration. The AI observer is advisory and is not allowed to control lights. Verify fixture mappings and actual light output after updates. Keep manual control available and disable automation if fixture behavior is unexpected.

## Upgrade and rollback
1. Back up Home Assistant and the existing integration/package/dashboard files.
2. Replace only the integration folder and optional package files that belong to the target release.
3. Keep the existing config entry and stable unique IDs.
4. Restart Home Assistant, check logs, sensor.tank_status and actual fixture behavior.
5. If anything is wrong, restore the previous integration folder and package files from backup and restart.

## Version alignment warning
The standalone Aquarium OS manifest reports 3.3.18. The Home Assistant Config repository currently has a separate aquarium_lighting_v2 copy at 3.3.21. These are different repository snapshots. Do not copy files from both repositories into one integration folder. Choose the intended release source and verify the full folder as a unit.
