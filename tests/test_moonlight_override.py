"""Regression tests: a manually picked moonlight must stick.

Karl picked Midnight Lagoon while weather was Clear (linked palette Silver
Moon) and scene/day-program reapply kept stomping it back. These tests drive
the real TankController methods with Home Assistant stubbed out.
"""
import asyncio
import datetime
import importlib.util
import json
import pathlib
import sys
import types

ROOT = pathlib.Path(__file__).parents[1]
COMPONENT = ROOT / "custom_components" / "aquarium_lighting_v2"


def _load_controller_module():
    # Stub the Home Assistant imports controller.py needs at import time.
    ha = types.ModuleType("homeassistant")
    core = types.ModuleType("homeassistant.core")
    core.HomeAssistant = object
    helpers = types.ModuleType("homeassistant.helpers")
    event = types.ModuleType("homeassistant.helpers.event")
    event.async_track_time_interval = lambda *a, **k: (lambda: None)
    event.async_call_later = lambda *a, **k: (lambda: None)
    storage = types.ModuleType("homeassistant.helpers.storage")

    class Store:
        def __init__(self, hass, version, key):
            self.saved = None

        async def async_load(self):
            return self.saved

        async def async_save(self, data):
            self.saved = data

    storage.Store = Store
    util = types.ModuleType("homeassistant.util")
    dt = types.ModuleType("homeassistant.util.dt")
    dt.now = lambda: datetime.datetime.now(datetime.timezone.utc)
    dt.as_local = lambda value: value
    util.dt = dt
    for name, module in {
        "homeassistant": ha,
        "homeassistant.core": core,
        "homeassistant.helpers": helpers,
        "homeassistant.helpers.event": event,
        "homeassistant.helpers.storage": storage,
        "homeassistant.util": util,
        "homeassistant.util.dt": dt,
    }.items():
        sys.modules.setdefault(name, module)

    # Load const + controller as a package so relative imports resolve.
    pkg_name = "aquarium_lighting_v2_under_test"
    pkg = types.ModuleType(pkg_name)
    pkg.__path__ = [str(COMPONENT)]
    sys.modules[pkg_name] = pkg
    for sub in ("const", "controller"):
        spec = importlib.util.spec_from_file_location(
            f"{pkg_name}.{sub}", COMPONENT / f"{sub}.py"
        )
        module = importlib.util.module_from_spec(spec)
        sys.modules[f"{pkg_name}.{sub}"] = module
        spec.loader.exec_module(module)
    return sys.modules[f"{pkg_name}.controller"]


controller_module = _load_controller_module()
TankController = controller_module.TankController


class _Entry:
    entry_id = "test-entry"
    data = {}
    options = {}


def _make_controller():
    c = TankController.__new__(TankController)
    # Run __init__ with inert hass/entry; Store is stubbed above.
    hass = types.SimpleNamespace(
        config_entries=types.SimpleNamespace(
            async_update_entry=lambda entry, options: None
        )
    )
    TankController.__init__(c, hass=hass, entry=_Entry())
    c.saved_payloads = []

    async def fake_save():
        c.saved_payloads.append(
            {
                "moonlight": c.moonlight,
                "moonlight_manual_override": c.moonlight_manual_override,
            }
        )

    async def fake_update(force=False):
        return None

    async def fake_notify(*args, **kwargs):
        return None

    c._save = fake_save
    c.async_update = fake_update
    c._notify_central = fake_notify
    return c


def run(coro):
    return asyncio.run(coro)


def test_manual_moonlight_sticks_across_weather_change():
    c = _make_controller()
    run(c.async_set("weather", "Clear"))
    assert c.moonlight == "Silver Moon"  # linked default applies first
    run(c.async_set("moonlight", "Midnight Lagoon"))
    assert c.moonlight_manual_override is True
    run(c.async_set("weather", "Rain"))
    assert c.weather == "Rain"
    assert c.moonlight == "Midnight Lagoon"  # not Deep Ocean Moon


def test_manual_moonlight_sticks_across_scene_and_day_program_reapply():
    c = _make_controller()
    run(c.async_set_scene("Blue Lagoon"))
    assert c.weather == "Clear"
    assert c.moonlight == "Silver Moon"
    run(c.async_set("moonlight", "Midnight Lagoon"))
    # Reapplying the same scene (day program) and a different Clear scene
    # must both leave the manual pick alone.
    run(c.async_set_scene("Blue Lagoon"))
    assert c.moonlight == "Midnight Lagoon"
    run(c.async_set_scene("Tropical Paradise"))
    assert c.weather == "Clear"
    assert c.moonlight == "Midnight Lagoon"
    # A scene with different weather still cannot stomp it.
    run(c.async_set_scene("Amazon Blackwater"))
    assert c.weather == "Rain"
    assert c.moonlight == "Midnight Lagoon"


def test_weather_link_still_applies_without_manual_override():
    c = _make_controller()
    assert c.moonlight_manual_override is False
    run(c.async_set("weather", "Storm"))
    assert c.moonlight == "Blood Moon"
    run(c.async_set_scene("Blue Lagoon"))
    assert c.moonlight == "Silver Moon"


def test_follow_weather_switch_is_the_explicit_relink():
    c = _make_controller()
    run(c.async_set("weather", "Clear"))
    run(c.async_set("moonlight", "Midnight Lagoon"))
    run(c.async_set("weather", "Rain"))
    assert c.moonlight == "Midnight Lagoon"
    # Turning follow back on re-links immediately to current weather.
    run(c.async_set_moonlight_follow_weather(True))
    assert c.moonlight_manual_override is False
    assert c.moonlight == "Deep Ocean Moon"
    run(c.async_set("weather", "Clear"))
    assert c.moonlight == "Silver Moon"
    # Turning follow off holds the current pick again.
    run(c.async_set_moonlight_follow_weather(False))
    assert c.moonlight_manual_override is True
    run(c.async_set("weather", "Storm"))
    assert c.moonlight == "Silver Moon"


def test_automatic_moonlight_write_cannot_stomp_manual_pick():
    c = _make_controller()
    run(c.async_set("moonlight", "Midnight Lagoon"))
    # Timed rotation writes with manual=False.
    run(c.async_set("moonlight", "Aurora", manual=False))
    assert c.moonlight == "Midnight Lagoon"
    # Without an override, automatic writes still work.
    c2 = _make_controller()
    run(c2.async_set("moonlight", "Aurora", manual=False))
    assert c2.moonlight == "Aurora"
    assert c2.moonlight_manual_override is False


def test_override_flag_is_persisted_in_save_payload():
    c = _make_controller()
    run(c.async_set("moonlight", "Midnight Lagoon"))
    assert c.saved_payloads[-1] == {
        "moonlight": "Midnight Lagoon",
        "moonlight_manual_override": True,
    }
    # The real _save writes the flag into the store payload.
    source = (COMPONENT / "controller.py").read_text()
    save_body = source[source.index("async def _save"):]
    assert '"moonlight_manual_override": self.moonlight_manual_override' in save_body


def test_restore_migration_preserves_pre_flag_manual_pick():
    restore = TankController._restore_moonlight_override
    # Karl's live state at upgrade time: Clear weather, Midnight Lagoon.
    assert restore({"weather": "Clear", "moonlight": "Midnight Lagoon"}) is True
    # Saved value equals the linked palette: no override, link keeps working.
    assert restore({"weather": "Clear", "moonlight": "Silver Moon"}) is False
    # Explicit flag always wins.
    assert restore(
        {"weather": "Clear", "moonlight": "Midnight Lagoon",
         "moonlight_manual_override": False}
    ) is False
    assert restore(
        {"weather": "Clear", "moonlight": "Silver Moon",
         "moonlight_manual_override": True}
    ) is True
    assert restore({}) is False


def test_export_import_roundtrip_keeps_override():
    c = _make_controller()
    run(c.async_set("weather", "Clear"))
    run(c.async_set("moonlight", "Midnight Lagoon"))
    exported = c.export_settings()
    assert exported["settings"]["moonlight_manual_override"] is True

    c2 = _make_controller()
    run(c2.async_import_settings(json.dumps(exported)))
    assert c2.moonlight == "Midnight Lagoon"
    assert c2.moonlight_manual_override is True
    run(c2.async_set_scene("Blue Lagoon"))
    assert c2.moonlight == "Midnight Lagoon"


def test_import_old_backup_without_flag_migrates():
    c = _make_controller()
    old_backup = {
        "schema": 1,
        "settings": {"weather": "Clear", "moonlight": "Midnight Lagoon"},
    }
    run(c.async_import_settings(json.dumps(old_backup)))
    assert c.moonlight_manual_override is True
    run(c.async_set("weather", "Rain"))
    assert c.moonlight == "Midnight Lagoon"
