# Aquarium OS 3.3.17 upgrade

1. Back up the current Home Assistant configuration.
2. Replace `custom_components/aquarium_lighting_v2` with the folder from this release.
3. Restart Home Assistant.
4. Confirm Auto Day Program is enabled and Glowrium profile intensity is nonzero.
5. During a non-storm cinematic event, verify that Glowrium continues following the current phase recipe.
6. Confirm Fluval native effects remain uninterrupted and ColorCast is the only fixture temporarily tinted by ordinary cinematic events.
