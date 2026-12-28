# Aquarium OS: Bringing Aquarium Lighting and Care Into Home Assistant

Aquarium OS is a Home Assistant-centered project for coordinating aquarium lighting, fixture controls, dashboards, and optional care tools. The goal is to make lighting behavior understandable and manageable from one place while keeping important safety boundaries clear.

The standalone repository's documented release is Aquarium OS 3.3.18. Its aquarium_lighting_v2 integration brings together a daily photoperiod, lighting profiles, local simulated tank weather, moonlight, Fluval native effects, Glowrium spectrum channels, and ColorCast accent lighting. A Lovelace dashboard provides controls and status information.

Optional YAML packages extend the system. The care package adds reminders and water-test trend helpers. The AI observer uses LLM Vision to inspect a still image on a conservative schedule and provide an advisory summary. It is not a diagnostic system and is not permitted to control the aquarium lights. Another optional package coordinates room lighting with Jellyfin playback; the aquarium accent is disabled by default and is designed not to change the tank's core lighting schedule or life-support equipment.

## Installation overview

Back up Home Assistant first. Copy the aquarium_lighting_v2 integration folder into config/custom_components/aquarium_lighting_v2, keep the existing config entry, import the Tank Lighting dashboard, and restart Home Assistant. Install Mushroom and ApexCharts Card through HACS if you use the dashboard. Optional YAML packages should be installed individually, only after their dependencies and entity IDs have been checked.

The repository includes a release-specific installation guide and entity reference. Read those before replacing an existing installation: https://github.com/krl22tosh/aquarium-os

## Safety first

Aquarium OS is a lighting and monitoring project, not an aquarium life-support controller. Water readings and care reminders are informational. The observer is advisory. The documented lighting integration does not control heaters or filtration. After an update, verify fixture mapping and actual output before leaving the aquarium unattended.

## How the project was created

This is a human-directed, AI-assisted project. I defined the aquarium goals, hardware requirements, lighting behavior, priorities, and safety boundaries. I used Claude, ChatGPT, and Google AI tools on their free tiers. I would compare their suggestions by taking an idea or solution from one assistant to another, asking them to critique it, checking disagreements, and iterating until I had a direction I was comfortable with.

Those AI tools helped with research, Home Assistant configuration, Python and YAML implementation, troubleshooting, test ideas, and documentation. They were collaborators, not independent owners of the project. I made the decisions, evaluated the results, and remain responsible for how the configuration is used.

Project source: https://github.com/krl22tosh/aquarium-os
