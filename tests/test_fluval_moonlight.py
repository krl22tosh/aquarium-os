"""Regression tests: Fluval joins moonlight on RGB only, white always 0%.

Karl, 2026-12-31: the Fluval (RGB+white) should be part of moonlights at
night, obviously not using the white channel. These tests drive the real
TankController level calculation for every moonlight scene.
"""
import asyncio
import datetime
import pathlib

from test_moonlight_override import _make_controller, controller_module

ROOT = pathlib.Path(__file__).parents[1]
COMPONENT = ROOT / "custom_components" / "aquarium_lighting_v2"
const = controller_module.__dict__.get("MOONLIGHT_RGB")


def _levels(controller, name):
    return controller._fluval_moonlight_levels(name)


def test_every_moonlight_scene_white_zero_blue_dominant_low():
    c = _make_controller()
    for name in controller_module.MOONLIGHT_OPTIONS:
        white, red, green, blue = _levels(c, name)
        assert white == 0, name
        assert blue >= red and blue >= green, (name, red, green, blue)
        assert blue <= 8, (name, blue)


def test_known_scene_levels():
    c = _make_controller()
    # W/R/G/B percentages.
    assert _levels(c, "Full Moon") == (0, 4, 3, 6)
    assert _levels(c, "Midnight Lagoon") == (0, 0, 1, 3)
    assert _levels(c, "Violet cave") == (0, 1, 0, 3)
    assert _levels(c, "Supermoon") == (0, 5, 3, 8)
    assert _levels(c, "Crescent Moon") == (0, 0, 0, 1)
    assert _levels(c, "New Moon") == (0, 0, 0, 0)
    assert _levels(c, "Off") == (0, 0, 0, 0)


def test_switch_off_and_excluded_profiles_stay_dark():
    c = _make_controller()
    c.fluval_moonlight_enabled = False
    assert _levels(c, "Full Moon") == (0, 0, 0, 0)
    c.fluval_moonlight_enabled = True
    for profile in ("Glowrium Only", "ColorCast Only",
                    "Glowrium + ColorCast", "Maintenance"):
        c.profile = profile
        assert _levels(c, "Full Moon") == (0, 0, 0, 0), profile
    c.profile = "Freshwater Planted"
    assert _levels(c, "Full Moon") == (0, 4, 3, 6)


def test_scheduled_levels_early_night_hold_and_blackout_zero():
    c = _make_controller()
    c.moonlight = "Midnight Lagoon"
    # Pin the clock math: sunset 17:00, moon start +100 min, blackout 00:00,
    # fade 60 min. Early Night holds the moonlight levels exactly.
    c.sunset_to_moon_minutes = 100
    c.moon_off_time = datetime.time(0, 0)
    c.moon_fade_minutes = 60
    sunset = datetime.datetime(2026, 12, 31, 17, 0)
    sunrise = datetime.datetime(2026, 12, 31, 7, 39)
    early = datetime.datetime(2026, 12, 31, 20, 0)
    assert c._scheduled_levels(early, sunrise, sunset) == (0, 0, 1, 3)
    # Late Night fades toward blackout; white never comes back.
    late = datetime.datetime(2026, 12, 31, 23, 30)
    white, red, green, blue = c._scheduled_levels(late, sunrise, sunset)
    assert white == 0 and blue <= 3
    # Blackout is true zero on every channel.
    blackout = datetime.datetime(2027, 1, 1, 2, 0)
    assert c._scheduled_levels(blackout, sunrise, sunset) == (0, 0, 0, 0)


def test_exact_apply_never_scales_or_uses_white():
    c = _make_controller()
    calls = []

    reported = {}

    class _Services:
        async def async_call(self, domain, service, data, blocking=True):
            calls.append((domain, service, dict(data)))
            reported[data["entity_id"]] = str(data["value"])

    class _State:
        def __init__(self, state):
            self.state = state

    c.hass.services = _Services()
    c.hass.states = type(
        "S", (), {"get": staticmethod(lambda eid: _State(reported.get(eid, "0")))}
    )()
    c.active_effect = "Off"
    c._last_channel_values = None
    asyncio.run(c._apply_profile_channels((0, 4, 3, 6), exact=True))
    sent = {call[2]["entity_id"]: call[2]["value"] for call in calls}
    assert sent == {
        "number.aquarium_fluval_white": 0,
        "number.aquarium_fluval_red": 4,
        "number.aquarium_fluval_green": 3,
        "number.aquarium_fluval_blue": 6,
    }
    # A 1% scene change still syncs in exact mode (no close-enough suppression).
    calls.clear()
    asyncio.run(c._apply_profile_channels((0, 4, 3, 5), exact=True))
    assert calls
    # Identical levels do not spam BLE writes.
    calls.clear()
    asyncio.run(c._apply_profile_channels((0, 4, 3, 5), exact=True))
    assert calls == []
    # Commanded but not confirmed (e.g. fixture was off at startup): the
    # next pass rewrites instead of trusting the cache.
    reported["number.aquarium_fluval_blue"] = "0"
    asyncio.run(c._apply_profile_channels((0, 4, 3, 5), exact=True))
    assert calls


def test_fluval_moonlight_choice_persists_and_exports():
    c = _make_controller()
    assert c.fluval_moonlight_enabled is True
    assert c.export_settings()["settings"]["fluval_moonlight_enabled"] is True
    source = (COMPONENT / "controller.py").read_text()
    assert '"fluval_moonlight_enabled": self.fluval_moonlight_enabled' in source
    assert 'saved.get("fluval_moonlight_enabled", True)' in source
    switch = (COMPONENT / "switch.py").read_text()
    assert "TankFluvalMoonlightSwitch" in switch
    dashboard = (ROOT / "dashboard" / "Tank_Lighting_Dashboard.yaml").read_text()
    assert "Fluval Moonlight — RGB only (white 0%)" in dashboard
    assert "number.aquarium_fluval_white" in dashboard
