# Aquarium OS 3.3.23 — Aquarium Monitoring & Care Expansion
## Aquarium AI Observer and Jellyfin Entertainment Lighting (optional packages)

The optional `packages/aquarium_ai_observer.yaml` adds a low-load camera observer using your supplied LLM Vision provider ID and `moondream:v2` model. It inspects `camera.fishcam` once per hour at minute 17 and includes a manual Inspect Now script. The report is advisory and stored as a 255-character summary in an `input_text` helper; the full analysis is retained in the LLM Vision timeline. The prompt now requires a clean `CONFIDENCE: High/Medium/Low` first line and prohibits health, chemistry, and lighting-control claims. It is intentionally not allowed to control lights. Enable packages in `configuration.yaml` if packages are not already loaded, then restart Home Assistant. Install/configure LLM Vision first.

Version 3.3.18 adds recurring care reminders and numeric water-test trend sensors to the optional care package. It also adds a combined Glowrium/Fluval/ColorCast 24-hour output chart, fixture mapping diagnostics, and validated settings backup/restore. See `docs/INSTALL_3.3.18.md` before updating.

Current version is 3.3.23 (see `docs/3.3.23_RELEASE_NOTES.md`); earlier notes remain as release history.

The analyzer sends one still image per inspection, not a video clip. Moondream 2 is image-capable but not a native video model; video analysis would require a video/frame-extraction workflow and may be heavier on the older hardware. The hourly schedule is deliberately conservative.


The optional `packages/jellyfin_entertainment_lighting.yaml` adds playback-aware lighting for `media_player.shield_6`, with independent master, living-room, and aquarium-accent toggles. It snapshots the prior room and ColorCast states and restores them on pause/stop/off or when the relevant feature is disabled. The optional aquarium cue touches only `light.aquarium_atmosphere` at 3% blue with a 30-second fade, only when `switch.aquariumfilter` is on, and defaults OFF. The package also reacts when a toggle is enabled during active playback and restores on unavailable playback state. It never changes Glowrium, Fluval channels/effects, the photoperiod, aquarium schedule, filter, or air pump. The aquarium accent defaults OFF. The Tank Status sensor now exposes all six Glowrium channels with live on/off state, brightness, and available color metadata.

To install both packages, copy the YAML files into your configured Home Assistant packages directory (or merge them into your existing package files), ensure packages are enabled under `homeassistant: packages:`, and restart Home Assistant. The packages are optional and can be removed independently.

Observer entities: `input_boolean.aquarium_ai_observer_enabled`, `script.aquarium_ai_observer_inspect_now`, `input_datetime.aquarium_ai_observer_last_run`, `input_text.aquarium_ai_observer_last_status`, and `input_text.aquarium_ai_observer_last_report`.



A compact Home Assistant integration for the aquarium. It keeps local tank weather, a daily photoperiod, lighting profiles, Fluval native effects, and direct fixture controls in one place.

## Install
1. Back up Home Assistant.
2. Replace `custom_components/aquarium_lighting_v2/` with the folder in this 3.3.23 package.
3. Restart Home Assistant. Keep the existing integration config entry.
4. Import `dashboard/Tank_Lighting_Dashboard.yaml` as a Lovelace dashboard.

Fixture entity changes saved from the integration options now reload the integration automatically, so the updated mappings take effect without a separate Home Assistant restart.

The integration domain remains `aquarium_lighting_v2`. Existing World, Weather, Daylight, Moonlight, and Storm Now unique IDs are retained. The 3.3.14 release adds independent phase-ramp durations, a six-phase cinematic clock, and an Auto/Manual master authority model. The selected Day Program governs the full Auto cycle; Manual leaves fixture controls to you. The dashboard includes Mushroom and ApexCharts cards.

## Main controls
- **Lighting profile:** Freshwater, Freshwater Planted, Reef. Sets the Glowrium enable state and output intensity; Fluval remains the plant-light profile fixture.
- **World:** changes all three fixture recipes: Fluval channel balance, Glowrium spectrum when enabled, and ColorCast accent color/brightness. The 09:00–19:00 default photoperiod remains unchanged.
- **Weather:** local simulation only. Selecting a new weather value cancels a temporary Storm Now event and immediately replaces the Fluval Thunderstorm effect.
- **Photoperiod:** Natural or fixed 8/10/12/14-hour day length.
- **Moonlight:** silver, amber cave, emerald grotto, violet cave, teal abyss, warm moon, or off. Glowrium, ColorCast, and the Fluval (RGB only, white channel always 0% at night, low blue/purple levels) all follow the selected moonlight; the **Fluval Moonlight** switch can opt the Fluval out, and that choice sticks. A manually picked moonlight sticks across Weather and Scene/Day Program changes; the weather-linked palette is the default only while **Moonlight Follows Weather** (`switch.tank_moonlight_follows_weather`) is on, and turning it back on re-links immediately.
- **Automatic schedule:** enable/disable scheduled RGBW profile control. Turn it off before using manual Fluval channel sliders; turn it on to resume the current schedule.
- **Transition length, sunrise/sunset offsets, and a moonlight off time:** controls the gradual sunrise and sunset ramps.
- **Storm Now:** starts a four-minute Fluval Thunderstorm effect. Changing Weather cancels it immediately.

## Manual fixture controls
The dashboard exposes the existing `number.aquarium_fluval_white/red/green/blue` controls, the individual `light.aquarium_glowrium_*` channels, and `light.aquarium_atmosphere` (ColorCast).

## Fluval effect safety
When a Fluval native effect is active, the integration sends no RGBW channel, brightness, or color commands to Fluval. It only changes to another native effect. When weather returns to Clear/Local-clear or the schedule is otherwise in a non-effect state, it first selects the Fluval `Off` effect, then resumes channel control. If Fluval does not report the requested effect in `effect_list`, the integration reports that instead of silently pretending it worked.

Tank weather never reads Home Assistant outdoor weather entities.


## Version 2.0.7

- Migrates existing entity IDs to the short `tank_*` names using stable entity unique IDs.
- Fixes status sensor event updates by scheduling state writes on Home Assistant's event loop.
- Adds a persistent Random Storms switch. Storms start at randomized 2–6 hour intervals, last four minutes, and choose Fluval's native `Thunderstorm` or `Lightning` effect.
- During a random storm, Glowrium channels are turned off and ColorCast produces irregular white/blue flashes. The normal schedule resumes after the event.
- Adds status attributes for control mode, tank phase, simulated weather, moonlight activity, storm state, and selected Fluval effect.
- Manual mode pauses the automatic schedule and random storm timer.


## World and lighting profile behavior (2.0.7)

- **World** changes the Fluval channel balance, the Glowrium color spectrum (when enabled by the selected profile), and the ColorCast rear accent color/brightness. Each destination has a visibly distinct palette, including full-spectrum color scenes and outer-space destinations.
- **Lighting profile** controls Glowrium enable/intensity independently: Freshwater = off, Freshwater Planted = 45%, High-Tech Planted = 65%, Low-Light Biotope = 20%, Blackwater = 18%, Reef = 100%, Soft Coral Reef = 72%, Color Showcase = 85%. It does not select the world palette.
- Fluval values remain in the fixture's supported 0–100 range. World multipliers are clamped to that range.
- ColorCast remains on with a world-specific accent through the scheduled day/evening, changes brightness by phase, and is off during blackout. Storm flashes temporarily take control of ColorCast, then the world accent is restored.
- During a Fluval native weather effect, no RGBW channel writes are sent to Fluval; its native effect remains protected.


## Profiles and destinations (2.0.9)

Profiles: Freshwater, Freshwater Planted, High-Tech Planted, Low-Light Biotope, Blackwater, Reef, Soft Coral Reef, and Color Showcase. Freshwater turns Glowrium off; Freshwater Planted turns it on at 45%; the remaining profiles use their listed profile intensity.

Destinations include freshwater and marine biotopes, tropical and polar waters, vivid color scenes, and outer-space scenes: Moon Base, Lunar Surface, Mars Horizon, Saturn Rings, Orion Nebula, Andromeda Galaxy, Deep Space, Pulsar, Solar Flare, and Cosmic Rainbow. Selecting a destination updates Fluval RGBW percentages, Glowrium's six-channel spectrum when enabled, and ColorCast's RGB accent.

## Central Notification Integration (2.0.9)
Aquarium Lighting routes controller startup, world/profile changes, storm start/end, lighting-phase transitions, and fixture availability/recovery alerts through `script.central_notify` (category `aquarium`). Notification delivery is fail-safe: missing notification script or delivery errors are logged and do not interrupt light control.


## Aquarium Lighting 3.2 — Daily Automation Director

The 3.1 build adds a coordinated daily rotation layer while preserving the `aquarium_lighting_v2` domain and existing unique IDs.

### Daylight schedule modes
- **Actual Sun:** follows the Home Assistant `sun.sun` integration and the location configured in Home Assistant. Sunrise and sunset offsets are independently adjustable from -180 to +180 minutes.
- **Daily Times:** repeats the configured local sunrise and sunset times. Defaults remain 09:00 and 19:00.
- **Date & Time Override:** uses the selected date/time as the sunrise anchor for that date, with a 10-hour daylight span. Outside that date, the repeating daily times remain the fallback.

Moonlight begins after the sunset transition. The three fixtures fade toward zero over the configurable moonlight fade duration (default 60 minutes) before the blackout time (default midnight). The hard blackout remains authoritative.

### Daily rotation defaults
World 4 hours; weather 90 minutes; atmosphere 90 minutes; mood 60 minutes; director 3 hours; spectrum 3 hours; moonlight color 2 hours during the Moonlight phase. Cinematic events occur at randomized 2–6 hour intervals. Each category has its own enable switch. Seasonal themes are intentionally excluded from all automatic rotation and remain manual-only.

Turning off **Tank Schedule** pauses automatic daylight control and all creative rotations; turning it back on resumes automation. Events and rotations are suppressed during the configured blackout.

The Daily Director dashboard view exposes schedule modes, time inputs, date/time override, offsets, moonlight fade, per-system rotation switches, and recent automation history.


## 3.2 Scene and content expansion

3.2 adds an expanded world/profile/creative catalog and an Aquarium Scene selector.
Scenes set world, weather, atmosphere, mood, and spectrum together; after application,
individual selectors remain available for customization. The scene selection is stored.
Auto Director can rotate complete scenes instead of independently rotating the scene
components, reducing conflicting changes.

Environmental Awareness reads the configured room ambient sensors:
- `sensor.aquarium_glowrium_water_temperature` (room ambient; legacy entity ID)
- `sensor.living_room_lv_ble_proxy_living_room_temperature` (living-room ambient)

The status attributes show both readings and their difference. No aquarium-water
temperature control or heater automation is included. Ambient influence is not enabled
in this release; telemetry only.

Some newly added creative labels are catalog choices and do not yet have unique
lighting behavior. Profile safety remains the primary fixture control.


## 3.3.0 Motion & Immersion update

This build adds the Motion Engine selectors and a coordinated experience catalog.

- Motion modes: Off, Subtle, Natural, Cinematic, Dynamic, Custom.
- Motion styles: Water Shimmer, Caustic Ripple, Wave Sweep, Current Drift, Color Drift, Spectrum Sweep, Rolling Gradient, Color Morph, Prism Rotation, Breathing Glow, Soft Pulse, Deep Glow, Aurora Flow, Bioluminescent Wave, Starlight Twinkle, Cosmic Drift, Firefly Glow, Mist Drift, Sunlight Breakthrough.
- Motion intensity and speed are adjustable.
- Scenes now include motion recipes and can be customized after selection.
- The dashboard uses the corrected scene, schedule, sunrise/sunset, datetime, moonlight fade, and rotation entity IDs supplied by the user, and includes a separate How It Works view.

Motion is implemented as periodic accent updates for ColorCast and profile-permitted Glowrium. Fluval remains the scheduled primary illumination/native-effect fixture; its channels are not independently animated by this motion loop. Native Fluval effects must not receive RGB/channel writes. This package is source-tested but not live-tested on the user's Home Assistant instance.


## Organized dashboard update

The dashboard is reorganized into Overview, Daily Director, Motion Studio, Room & Cinema, Visual Intelligence, Fixtures, and Guide views. Existing integration entity IDs and the corrected schedule entities are retained.

The Room & Cinema view uses the supplied entities `media_player.shield_6` (Jellyfin playback), `media_player.living_room_android_tv_sheild` (Shield Android TV), `media_player.55_crystal_uhd_4` (Samsung TV), and `light.living_room_lights` (four-lamp group). This dashboard exposes their current controls and status. It does **not** yet automatically synchronize media playback with aquarium/room lighting; that requires a separate tested save/restore controller. The default remains Aquarium Only.

The Visual Intelligence view exposes `camera.fishcam` and documents the advisory-only local vision workflow. It does not create a new LLM Vision automation.


## 3.3.2 moonlight correction

- Lunar phase now controls actual output intensity on Glowrium, Fluval scheduled moon levels, and ColorCast. New Moon is intentionally near-black (2% of the normal moonlight look); Crescent, Quarter, Gibbous, Full, and Supermoon progressively brighten.
- The motion engine now respects the lunar intensity multiplier instead of overriding a dim moon scene with its normal animation brightness.
- Status sensor adds `moonlight_intensity_percent` so the selected lunar brightness is visible.
- Lighting profile and world remain independent: the profile controls Glowrium enable/master intensity for the aquarium type; the world controls the visual spectrum/palette. Deep Ocean + Freshwater Planted is therefore a valid visual pairing, not an automatic reef-care profile.

## 3.3.5 — Live Glowrium Status, Observer Confidence, and Playback Toggle Fixes

- `sensor.tank_status` now includes `glowrium_channels` for white, red, blue, cyan, violet, and UVA. Each channel reports its Home Assistant state, reported brightness (raw and percent), and available color/effect metadata. `glowrium_channel_levels_percent` provides a compact six-channel percentage map. The status sensor refreshes when any of the six Glowrium entities changes.
- The Live Spectrum Monitor dashboard card displays all six Glowrium channel states and reported brightness percentages alongside Fluval's four channel levels.
- The AI Observer prompt requires a clean confidence line (High/Medium/Low), visible-only observations, and no health/chemistry diagnosis or equipment/light recommendations. The helper is explicitly labelled as a 255-character summary; the full analysis remains in the LLM Vision timeline. Dashboard controls now include the observer enable switch, Inspect Now script, last-run time, status, and summary.
- Jellyfin cinema controls now apply immediately when the master, room-sync, or aquarium-accent toggle is enabled during active playback. A player becoming unavailable also restores the saved light states. The aquarium accent remains optional and OFF by default; Glowrium, Fluval, photoperiod, schedule, filter, and aeration remain untouched.

Glowrium percentages are the brightness values reported by Home Assistant light entities, not measured PAR or a biological-safety measurement.


## 3.3.7 hotfixes
- Added the missing Crystal Cavern world lighting recipe used by the Crystal Waters scene.
- Added a safe Caribbean Lagoon fallback for unknown world keys so schedule/motion callbacks cannot crash.
- Clamped animated ColorCast RGB values to 0–255 before Home Assistant service calls.
- Caught Fluval BLE command failures inside the scheduler so a disconnected Bluetooth device does not create unhandled background task exceptions; commands retry on later updates.
- Motion now animates only the rear ColorCast; it no longer dims/overrides Glowrium or writes animated levels to Fluval. Glowrium keeps the full world-spectrum photoperiod output, while Fluval keeps its scheduled plant-light profile.


## Startup recovery (retained from 3.3.8)

- Defers the initial fixture update until the six configured Glowrium channels have published usable Home Assistant states, waiting up to five minutes without blocking integration setup.
- Performs a forced full lighting pass after readiness; if channels remain unavailable, records a warning and leaves the regular one-minute controller tick to retry.
- Isolates per-channel Glowrium service errors so one unavailable channel cannot abort the whole controller update.
- Handles an unavailable or disconnected Fluval master independently; BLE failures no longer abort the Glowrium/ColorCast update path.
- Cancels the background startup task cleanly when the integration unloads.
- Does not change scene recipes, photoperiod, rotation settings, or fixture roles. Motion remains ColorCast-only.


## 3.3.9 additions
See `docs/3.3.9_RELEASE_NOTES.md`. Install `packages/aquarium_os_care.yaml` alongside the existing Aquarium AI Observer and Jellyfin packages. Import the updated dashboard YAML as a dashboard view. Water temperature is read-only.

Install procedure: see `docs/INSTALL_3.3.9.md`.


## 3.3.14 cinematic day cycle
See `docs/3.3.14_RELEASE_NOTES.md` for the slow blackout-to-sunrise-to-midday-to-sunset-to-moonlight-to-blackout behavior. Existing scene/world/profile selectors remain the source of the selected visual recipe.


## 3.3.14 cinematic phase controller

Auto mode treats the selected Aquarium Day Program as the authority for its scene, world, atmosphere, mood, and spectrum. Timed creative rotations are suppressed while Auto is active; the independent cinematic-event layer remains phase-gated. Manual mode hands fixture output to direct channel controls.

The phase engine now has independent persisted durations: blackout-to-sunrise (45 min), sunrise-to-midday (90 min), midday-to-sunset (90 min), sunset-to-moonlight (100 min), and moonlight-to-blackout (existing moonlight fade, 60 min default). The first four have independent sliders. Output updates use 60-second light transitions; ColorCast animation speed and brightness are capped more tightly at sunrise, sunset, and night.

Dashboard frontend dependencies: install Mushroom Cards and ApexCharts Card using HACS → Frontend, then reload the browser. A native Home Assistant temperature sensor remains the source; it is read-only and does not actuate a heater.


## 3.3.14 ColorCast and diagnostics
See `docs/3.3.14_RELEASE_NOTES.md` for live ColorCast feedback, hue-stable animation, phase-limited events, and phase/rotation diagnostics.

## Human–AI Collaboration & Credits

Aquarium OS is developed through a human-directed collaboration between its creator and AI development tools.

The project creator defines the aquarium-care goals, hardware and Home Assistant requirements, lighting behavior, safety boundaries, dashboard experience, and feature priorities. The creator reviews behavior, tests changes against the intended setup, reports problems, and decides which changes are accepted. AI tools assist with architecture, YAML and Python implementation, troubleshooting, documentation, and test development.

Aquarium-related automation is designed around the creator's stated safety requirements. AI assistance does not replace human review or authorize changes to real aquarium equipment; changes are subject to the project's documented safeguards and the creator's approval.
