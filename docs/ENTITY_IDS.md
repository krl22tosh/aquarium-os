# Tank Lighting 2.0.3 entities

## Daily setup
- `select.tank_profile`
- `select.tank_world`
- `select.tank_weather`
- `select.tank_daylight`
- `select.tank_moonlight`
- `switch.living_room_tank_lighting_fluval_moonlight` — on (default): Fluval joins the selected moonlight on RGB only, white channel always 0% at night; off: Glowrium + ColorCast only. The choice persists and sticks across Weather/Scene applies.
- `switch.living_room_tank_lighting_moonlight_follows_weather` — on: moonlight follows the weather-linked palette; picking Moonlight directly turns it off and the pick sticks across Weather and Scene/Day Program changes until this is turned back on.
- `switch.tank_schedule`
- `switch.tank_lighting_tank_random_storms`
- `number.tank_transition`
- `number.tank_sunrise_offset`
- `number.tank_sunset_offset`
- `time.tank_moon_off`
- `button.tank_storm_now`
- `sensor.tank_status`

Sunrise and sunset offsets are signed minutes: positive values move the event later; negative values move it earlier. Moonlight off time turns off both auxiliary moonlight and the scheduled low-level Fluval night profile.

## Existing fixture entities
- `light.aquarium_fluval_light`
- `number.aquarium_fluval_white`
- `number.aquarium_fluval_red`
- `number.aquarium_fluval_green`
- `number.aquarium_fluval_blue`
- `light.aquarium_glowrium_white`
- `light.aquarium_glowrium_red`
- `light.aquarium_glowrium_blue`
- `light.aquarium_glowrium_cyan`
- `light.aquarium_glowrium_violet`
- `light.aquarium_glowrium_uva`
- `light.aquarium_atmosphere`

## Status attributes

`sensor.tank_status` also exposes `glowrium_channels` and `glowrium_channel_levels_percent` for the six independent Glowrium channels (white, red, blue, cyan, violet, UVA), including live state and reported brightness percentage. A missing/unavailable light is reported as unavailable rather than estimated.


`sensor.tank_status` reports the active simulated weather, current tank phase, selected moonlight palette, whether moonlight is currently active, Fluval native effect, automatic/manual mode, and random-storm state. Weather is simulated locally and does not read outdoor Home Assistant weather entities.

## Random storms

When enabled and the automatic schedule is active, a storm begins after a randomized 2–6 hour wait. Each event lasts four minutes and chooses the Fluval native `Thunderstorm` or `Lighting` preset. Glowrium channels remain off; ColorCast produces irregular short white/blue flashes. The selected automatic lighting profile resumes after the event. Turning off the automatic schedule pauses random-storm timing so manual light adjustments are not interrupted.


## 3.1 Daily Director entities

- `select.tank_schedule_mode` — Actual Sun / Daily Times / Date & Time Override.
- `time.tank_sunrise_time` and `time.tank_sunset_time` — repeating local times.
- `datetime.tank_schedule_datetime` — one-date sunrise anchor.
- `number.tank_sunrise_offset` and `number.tank_sunset_offset` — independent offsets.
- `time.tank_moon_off` and `number.tank_moon_fade_minutes` — blackout and fade duration.
- `switch.tank_world_rotation`, `switch.tank_weather_rotation`, `switch.tank_atmosphere_rotation`, `switch.tank_mood_rotation`, `switch.tank_director_rotation`, `switch.tank_spectrum_rotation`, `switch.tank_moonlight_rotation`, `switch.tank_event_rotation` — independent automatic rotation switches.

Seasonal theme rotation is intentionally not provided.

## Scene selector (3.2)
- `select.tank_scene` — applies a scene preset; other selectors remain editable.
