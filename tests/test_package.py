import ast, json, pathlib, zipfile
ROOT = pathlib.Path(__file__).parents[1]
COMPONENT = ROOT / "custom_components" / "aquarium_lighting_v2"

def _version():
    return (ROOT/'VERSION').read_text().strip()

def test_manifest_version_and_domain():
    m=json.loads((COMPONENT/'manifest.json').read_text())
    assert m['version']==_version()
    assert m['domain']=='aquarium_lighting_v2'

def test_manifest_metadata_and_strings_mirror():
    m=json.loads((COMPONENT/'manifest.json').read_text())
    assert m['codeowners']==['krl22tosh']
    assert m['documentation']=='https://github.com/krl22tosh/aquarium-os'
    assert m['issue_tracker']=='https://github.com/krl22tosh/aquarium-os/issues'
    assert m['iot_class']=='local_polling'
    strings=json.loads((COMPONENT/'strings.json').read_text())
    english=json.loads((COMPONENT/'translations'/'en.json').read_text())
    assert strings==english

def test_python_sources_compile():
    for p in COMPONENT.glob('*.py'):
        ast.parse(p.read_text())

def test_three_fixture_and_channel_safety_preserved():
    c=(COMPONENT/'controller.py').read_text()
    assert 'number.aquarium_fluval_{channel}' in c
    assert 'max(0, min(100, round(value * factor * scale)))' in c
    assert 'effect-only call' in c
    assert 'async def _glowrium_world_output' in c
    assert 'async def _world_colorcast_output' in c

def test_requested_feature_controls_present():
    const=(COMPONENT/'const.py').read_text()
    for name in ('ATMOSPHERE_OPTIONS','MOOD_OPTIONS','DIRECTOR_OPTIONS','EVENT_OPTIONS','TIME_MACHINE_OPTIONS','SEASON_OPTIONS','SPECTRUM_PRESETS','SCENE_OPTIONS','SCENE_PRESETS'):
        assert name in const
    sel=(COMPONENT/'select.py').read_text()
    for name in ('Tank Atmosphere','Tank Mood','Tank Director','Tank Event','Tank Time Machine','Tank Season','Tank Spectrum'):
        assert name in sel

def test_excluded_features_absent_from_package():
    all_text='\n'.join(p.read_text(errors='ignore') for p in ROOT.rglob('*') if p.is_file() and p.name != 'test_package.py' and p.suffix in ('.py','.yaml'))
    assert 'choreography' not in all_text.lower()
    assert 'screensaver' not in all_text.lower()
    assert 'world explorer' not in all_text.lower()

def test_dashboard_has_monitor_and_controls():
    d=(ROOT/'dashboard'/'Tank_Lighting_Dashboard.yaml').read_text()
    for name in ('Live Spectrum Monitor','select.tank_lighting_tank_event','select.tank_lighting_tank_time_machine','select.tank_lighting_tank_season','select.tank_lighting_tank_spectrum'):
        assert name in d

def test_dashboard_yaml_loads():
    import yaml
    data=yaml.safe_load((ROOT/'dashboard'/'Tank_Lighting_Dashboard.yaml').read_text())
    assert data['title']==f'Aquarium OS {_version()}'
    assert data['views']


def test_dashboard_uses_registered_v3_entity_ids():
    d=(ROOT/'dashboard'/'Tank_Lighting_Dashboard.yaml').read_text()
    expected=(
        'select.tank_lighting_tank_atmosphere',
        'number.tank_lighting_tank_atmosphere_intensity',
        'select.tank_lighting_tank_mood',
        'select.tank_lighting_tank_director',
        'number.tank_lighting_tank_global_intensity',
        'number.tank_lighting_tank_warmth',
        'number.tank_lighting_tank_saturation',
        'select.tank_lighting_tank_spectrum',
        'select.tank_lighting_tank_event',
        'select.tank_lighting_tank_time_machine',
        'select.tank_lighting_tank_season',
    )
    for entity_id in expected:
        assert entity_id in d
    for stale_id in ('select.tank_atmosphere','select.tank_mood','select.tank_director',
                     'number.tank_global_intensity','number.tank_warmth','number.tank_saturation',
                     'select.tank_spectrum','select.tank_event','select.tank_time_machine',
                     'select.tank_season'):
        assert stale_id not in d


def test_daily_director_controls_and_rotation_defaults():
    c=(COMPONENT/'controller.py').read_text()
    for token in ('Actual Sun','Daily Times','Date & Time Override','async_set_schedule_datetime',
                  'async_set_rotation','_run_daily_rotations','_moon_fade_factor','_next_event_at'):
        assert token in c
    sw=(COMPONENT/'switch.py').read_text()
    for token in ('World Rotation','Weather Rotation','Atmosphere Rotation','Mood Rotation',
                  'Director Rotation','Spectrum Rotation','Moonlight Rotation','Cinematic Event Rotation'):
        assert token in sw
    assert 'season' not in c[c.index('async def _run_daily_rotations'):c.index('def _record_event')]

def test_schedule_platforms_and_dashboard_view():
    const=(COMPONENT/'const.py').read_text()
    assert '"datetime"' in const
    assert (COMPONENT/'datetime.py').exists()
    d=(ROOT/'dashboard'/'Tank_Lighting_Dashboard.yaml').read_text()
    for token in ('Daily Director','select.tank_lighting_daylight_schedule','time.tank_lighting_tank_sunrise_time',
                  'time.tank_lighting_tank_sunset_time','datetime.tank_lighting_tank_schedule_date_time',
                  'number.tank_lighting_moonlight_fade_duration','switch.tank_lighting_cinematic_event_rotation',
                  'switch.tank_lighting_moonlight_rotation'):
        assert token in d


def test_scene_engine_and_environmental_awareness():
    const=(COMPONENT/'const.py').read_text()
    controller=(COMPONENT/'controller.py').read_text()
    select=(COMPONENT/'select.py').read_text()
    sensor=(COMPONENT/'sensor.py').read_text()
    dashboard=(ROOT/'dashboard'/'Tank_Lighting_Dashboard.yaml').read_text()
    assert 'async def async_set_scene' in controller
    assert 'SCENE_PRESETS' in controller and 'SCENE_OPTIONS' in select
    assert 'Auto Director scene:' in controller
    assert 'environmental_awareness' in sensor
    assert 'sensor.aquarium_glowrium_water_temperature' in sensor
    assert 'sensor.living_room_lv_ble_proxy_living_room_temperature' in sensor
    assert 'Aquarium water temperature is read-only' in sensor
    assert 'select.tank_lighting_aquarium_scene' in dashboard
    assert 'How It Works' in dashboard
    assert 'Motion Engine' in dashboard
    assert 'Room Environment' in dashboard or 'Ambient Room Temperature' in dashboard
    assert 'SCENE_PRESETS' in const


def test_scene_catalog_values_and_profile_glowrium_gating():
    import importlib.util
    spec=importlib.util.spec_from_file_location('tank_const', COMPONENT/'const.py')
    module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    assert len(module.SCENE_OPTIONS)==len(module.SCENE_PRESETS)
    for scene, preset in module.SCENE_PRESETS.items():
        assert preset['world'] in module.WORLDS, scene
        assert preset['weather'] in module.WEATHER_OPTIONS, scene
        assert preset['atmosphere'] in module.ATMOSPHERE_OPTIONS, scene
        assert preset['mood'] in module.MOOD_OPTIONS, scene
        assert preset['spectrum_preset'] in module.SPECTRUM_PRESETS, scene
    assert module.GLOWRIUM_PROFILE_INTENSITY['Freshwater']==0
    assert module.GLOWRIUM_PROFILE_INTENSITY['Freshwater Planted']>0
    assert set(module.MOONLIGHT_OPTIONS)==set(module.MOONLIGHT_RGB)


def test_motion_engine_and_coordinated_scene_recipes():
    const=(COMPONENT/'const.py').read_text()
    controller=(COMPONENT/'controller.py').read_text()
    select=(COMPONENT/'select.py').read_text()
    number=(COMPONENT/'number.py').read_text()
    assert 'MOTION_MODE_OPTIONS' in const and 'ANIMATION_OPTIONS' in const
    assert 'async def _motion_update' in controller
    assert 'never polled here to prevent BLE queue congestion' in controller
    assert 'keep Fluval untouched' in controller
    assert 'async_set_motion_number' in controller
    assert 'motion_mode' in select and 'animation' in select
    assert 'motion_intensity' in number and 'motion_speed' in number
    assert len([x for x in const.splitlines() if 'motion_mode' in x]) > 0


def test_moonlight_phase_intensity_and_motion_cannot_override_new_moon():
    import importlib.util
    spec=importlib.util.spec_from_file_location('tank_const_moon', COMPONENT/'const.py')
    module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    levels=module.MOONLIGHT_INTENSITY
    assert levels['New Moon'] == 0.02
    assert levels['New Moon'] < levels['Crescent Moon'] < levels['Quarter Moon']
    assert levels['Quarter Moon'] < levels['Gibbous Moon'] < levels['Full Moon'] < levels['Supermoon']
    controller=(COMPONENT/'controller.py').read_text()
    assert 'MOONLIGHT_INTENSITY.get(self.moonlight, 0.10)' in controller
    assert 'lunar_scale * rise_fraction * self._moon_fade_factor' in controller
    motion=controller[controller.index('    async def _motion_update'):controller.index('    async def async_set_creative')]
    assert "baseline = self._colorcast_base_brightness" in motion
    assert 'baseline * brightness_factor' in motion
    sensor=(COMPONENT/'sensor.py').read_text()
    assert 'moonlight_intensity_percent' in sensor


def test_ai_observer_uses_supplied_llm_vision_configuration():
    import yaml
    package=yaml.safe_load((ROOT/'packages'/'aquarium_ai_observer.yaml').read_text())
    action=package['script']['aquarium_ai_observer_inspect_now']['sequence'][2]['data']
    assert action['provider']=='01M9K5XSGED1V8S2MB67M45JM9'
    assert action['model']=='moondream:v2'
    assert action['image_entity']==['camera.fishcam']
    assert action['target_width']==1280 and action['max_tokens']==2000
    assert action['store_in_timeline'] is True and action['expose_images'] is True
    assert 'llmvision.image_analyzer' in str(package)


def test_jellyfin_lighting_is_independently_switchable_and_aquarium_safe():
    import yaml
    package=yaml.safe_load((ROOT/'packages'/'jellyfin_entertainment_lighting.yaml').read_text())
    assert {'jellyfin_cinema_mode','jellyfin_living_room_sync','jellyfin_aquarium_accent'} <= set(package['input_boolean'])
    all_yaml=str(package)
    assert 'media_player.shield_6' in all_yaml
    assert 'light.living_room_lights' in all_yaml
    assert 'light.aquarium_atmosphere' in all_yaml
    assert 'switch.aquariumfilter' in all_yaml
    assert 'light.aquarium_glowrium_' not in all_yaml
    assert 'number.aquarium_fluval_' not in all_yaml
    assert 'photoperiod' not in all_yaml.lower()
    assert 'scene.create' in all_yaml and 'scene.turn_on' in all_yaml


def test_new_packages_and_dashboard_yaml_parse():
    import yaml
    for p in (ROOT/'packages').glob('*.yaml'):
        yaml.safe_load(p.read_text())
    dashboard=yaml.safe_load((ROOT/'dashboard'/'Tank_Lighting_Dashboard.yaml').read_text())
    room=next(v for v in dashboard['views'] if v['path']=='room-cinema')
    assert 'Jellyfin Entertainment Lighting' in str(room)
    assert 'Aquarium Cinema Safety' in str(room)


def test_status_sensor_reports_all_six_live_glowrium_channels():
    sensor=(COMPONENT/'sensor.py').read_text()
    for channel in ('white','red','blue','cyan','violet','uva'):
        assert f'"{channel}": c.cfg.get("glowrium_{channel}")' in sensor
    assert 'glowrium_channels' in sensor
    assert 'glowrium_channel_levels_percent' in sensor
    assert 'async_track_state_change_event' in sensor
    assert 'brightness_percent' in sensor


def test_observer_confidence_prompt_and_safe_summary():
    import yaml
    package=yaml.safe_load((ROOT/'packages'/'aquarium_ai_observer.yaml').read_text())
    action=package['script']['aquarium_ai_observer_inspect_now']['sequence'][2]
    prompt=action['data']['message']
    assert 'CONFIDENCE: High' in prompt and 'CONFIDENCE: Medium' in prompt and 'CONFIDENCE: Low' in prompt
    assert 'Never recommend changing aquarium lighting' in prompt
    assert '[:255]' in str(package)
    assert 'report_ok' in str(package)
    assert 'Inspection failed or timed out' in str(package)


def test_jellyfin_toggle_changes_apply_during_playback():
    import yaml
    package=yaml.safe_load((ROOT/'packages'/'jellyfin_entertainment_lighting.yaml').read_text())
    ids={a['id'] for a in package['automation']}
    assert 'jellyfin_cinema_enabled_during_playback' in ids
    assert 'jellyfin_room_sync_enabled_during_playback' in ids
    assert 'jellyfin_aquarium_accent_enabled_during_playback' in ids


def test_startup_recovery_waits_for_glowrium_and_isolates_fixture_failures():
    c=(COMPONENT/'controller.py').read_text()
    assert 'async def _async_startup_recovery' in c
    assert 'def _glowrium_entities_ready' in c
    assert 'self._startup_task = self.hass.async_create_task(self._async_startup_recovery())' in c
    assert 'asyncio.sleep(delay)' in c
    assert 'Glowrium channel' in c and 'will retry on next controller tick' in c
    assert 'Fluval device not ready; retrying' in c
    assert 'ColorCast update deferred; primary aquarium lighting will continue' in c


def test_phase_aware_rotation_and_night_events():
    c=(COMPONENT/'controller.py').read_text()
    assert 'Early Night' in c and 'Late Night' in c and 'Blackout' in c
    assert 'self.phase in ("Early Night", "Late Night")' in c
    assert 'brightness_pct' in c and 'phase_cap' in c and 'Temporary cinematic event' in c
    assert 'x not in ("Off", "Thunderstorm", "Blackout")' in c


def test_care_package_and_overview_dashboard():
    import yaml
    package=yaml.safe_load((ROOT/'packages'/'aquarium_os_care.yaml').read_text())
    assert 'aquarium_feeding_start' in package['script']
    assert 'aquarium_maintenance_start' in package['script']
    assert 'aquarium_maintenance_finish' in package['script']
    assert 'aquarium_care_restart_recovery' in [a['id'] for a in package['automation']]
    d=yaml.safe_load((ROOT/'dashboard'/'Tank_Lighting_Dashboard.yaml').read_text())
    overview=next(v for v in d['views'] if v['path']=='aquarium-overview')
    assert 'sensor.aquarium_glowrium_water_temperature' in str(overview)
    assert 'light.aquarium_glowrium_uva' in str(overview)
    assert 'script.aquarium_maintenance_start' in str(overview)


def test_slow_dramatic_six_phase_day_cycle():
    c=(COMPONENT/'controller.py').read_text()
    for token in ('dawn_start = sunrise - timedelta(minutes=self.dawn_ramp_minutes)',
                  'midday_start = sunrise + timedelta(minutes=self.sunrise_to_midday_minutes)',
                  'sunset_start = sunset - timedelta(minutes=self.midday_to_sunset_minutes)',
                  'moon_start = sunset + timedelta(minutes=self.sunset_to_moon_minutes)',
                  'sunset_levels', '_blackout_cutoff', 'Hard blackout from configured cutoff until the next dawn ramp begins'):
        assert token in c
    assert '"Sunrise": (0.58, 1.28, 0.88, 0.62, 0.72, 0.18)' in c
    assert '"Sunset": (0.28, 1.55, 0.72, 0.30, 0.62, 0.08)' in c


def test_master_auto_manual_and_day_program_controls():
    sel=(COMPONENT/'select.py').read_text()
    const=(COMPONENT/'const.py').read_text()
    controller=(COMPONENT/'controller.py').read_text()
    dash=(ROOT/'dashboard'/'Tank_Lighting_Dashboard.yaml').read_text()
    assert 'select.tank_lighting_aquarium_operating_mode' in dash
    assert 'select.tank_lighting_aquarium_day_program' in dash
    assert 'async_set_schedule(True)' in sel and 'async_set_schedule(False)' in sel
    assert 'async_set_scene(option)' in sel
    assert 'DAY_PROGRAM_OPTIONS' in const
    assert 'if not self.schedule_enabled:' in controller
    assert 'if not self.schedule_enabled:\n            return' in controller
    assert len(__import__('ast').literal_eval(const.split('DAY_PROGRAM_OPTIONS = ',1)[1].split('\n\n',1)[0])) == 23


def test_cinematic_phase_engine_has_independent_persisted_durations():
    c=(COMPONENT/'controller.py').read_text()
    for token in ('dawn_ramp_minutes', 'sunrise_to_midday_minutes', 'midday_to_sunset_minutes', 'sunset_to_moon_minutes', '_blackout_cutoff', 'phase_speed_cap'):
        assert token in c
    assert '"dawn_ramp_minutes": self.dawn_ramp_minutes' in c
    n=(COMPONENT/'number.py').read_text()
    for token in ('tank_dawn_ramp_duration', 'tank_sunrise_to_midday_duration', 'tank_midday_to_sunset_duration', 'tank_sunset_to_moon_duration'):
        assert token in n

def test_auto_day_program_suppresses_creative_rotation_overrides():
    c=(COMPONENT/'controller.py').read_text()
    assert 'Auto Day Program is the sole owner of creative recipe fields' in c
    assert 'if self.schedule_enabled:\n                continue' in c
    d=(ROOT/'dashboard'/'Tank_Lighting_Dashboard.yaml').read_text()
    assert 'custom:mushroom-select-card' in d
    assert 'custom:apexcharts-card' in d
    assert 'number.tank_lighting_blackout_to_sunrise_ramp' in d
    assert 'number.tank_lighting_sunrise_to_midday_ramp' in d
    assert 'sensor.aquarium_glowrium_water_temperature' in d


def test_colorcast_status_and_day_program_hue_authority():
    sensor=(COMPONENT/'sensor.py').read_text()
    controller=(COMPONENT/'controller.py').read_text()
    dashboard=(ROOT/'dashboard'/'Tank_Lighting_Dashboard.yaml').read_text()
    for token in ('"colorcast": colorcast','"intended_rgb"','"matches_intended_color"','"phase_transition"','"effective_enabled"','"suspended_by_day_program"'):
        assert token in sensor
    motion=controller[controller.index('    async def _motion_update'):controller.index('    async def async_set_creative')]
    assert 'Day Program animation (brightness only)' in motion
    assert '"brightness_pct": brightness' in motion
    assert 'round(g * (1 + .08' not in motion
    event=controller[controller.index('    async def _apply_cinematic_event'):controller.index('    async def async_update')]
    assert 'Glowrium, Fluval' in event
    assert '_glowrium_world_output' not in event
    assert 'phase_cap' in event
    assert 'previous_phase != self.phase' in controller
    assert 'self.phase == "Blackout" and self.event != "Off"' in controller
    assert 'brightness_matches' in controller
    assert 'ColorCast Output' in dashboard
    assert 'Rotation Authority — Live' in dashboard


def test_night_phase_boundaries_follow_configured_blackout_fade():
    controller=(COMPONENT/'controller.py').read_text()
    phase=controller[controller.index('    def _schedule_phase'):controller.index('    def _blackout_cutoff')]
    assert 'if now < blackout_fade_start:' in phase
    assert 'return "Early Night"' in phase
    assert 'return "Late Night"' in phase
    assert 'moon_start + timedelta(hours=2)' not in phase


def test_weather_selection_links_compatible_moonlight_one_way():
    const=(COMPONENT/'const.py').read_text()
    controller=(COMPONENT/'controller.py').read_text()
    select=(COMPONENT/'select.py').read_text()
    sensor=(COMPONENT/'sensor.py').read_text()
    switch=(COMPONENT/'switch.py').read_text()
    assert 'WEATHER_MOONLIGHT_MAP' in const
    # Weather link is a default only, guarded by the manual override flag.
    assert '_apply_weather_linked_moonlight' in controller
    assert 'moonlight_manual_override' in controller
    assert 'Weather linked moonlight:' in controller
    assert 'weather_moonlight_link' in sensor
    assert 'Moonlight Follows Weather' in switch
    assert 'async_set(self.key, option)' in select  # Moonlight remains directly selectable

def test_weather_moonlight_mapping_covers_all_weather_options():
    import importlib.util
    spec=importlib.util.spec_from_file_location('tank_const_weather', COMPONENT/'const.py')
    module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    assert set(module.WEATHER_MOONLIGHT_MAP) == set(module.WEATHER_OPTIONS)
    assert set(module.WEATHER_MOONLIGHT_MAP.values()) <= set(module.MOONLIGHT_OPTIONS)

def test_colorcast_rgb_tolerance_and_brightness_diagnostics():
    sensor=(COMPONENT/'sensor.py').read_text()
    assert 'rgb_tolerance_per_channel' in sensor
    assert 'rgb_channel_delta' in sensor
    assert 'matches_intended_brightness' in sensor
    assert 'all(delta <= colorcast_rgb_tolerance' in sensor


def test_fluval_joins_moonlight_rgb_only_white_zero():
    controller=(COMPONENT/'controller.py').read_text()
    scheduled=controller[controller.index('    def _scheduled_levels'):controller.index('    async def _apply_profile_channels')]
    # Fluval joins moonlight on RGB only; white is always 0 at night and
    # blackout still fades every channel to true zero.
    assert 'moon = self._fluval_moonlight_levels()' in scheduled
    assert 'return (0, red_level, green_level, blue_level)' in controller
    assert 'Fluval white channel must be 0 at night' in controller
    assert 'zeroing_channel' in controller
    assert 'Native Fluval effect' in controller
    sensor=(COMPONENT/'sensor.py').read_text()
    for token in ('fluval_diagnostics','expected_off','reported_channels','commanded_channels','confirmed_off'):
        assert token in sensor

def test_colorcast_reassertion_uses_rgb_tolerance():
    controller=(COMPONENT/'controller.py').read_text()
    assert 'normalized_rgb' in controller and 'target_normalized' in controller


def test_colorcast_hs_normalization_and_brightness_only_motion():
    controller=(COMPONENT/'controller.py').read_text()
    sensor=(COMPONENT/'sensor.py').read_text()
    assert 'normalized_rgb' in controller
    assert 'normalized_rgb' in sensor
    motion=controller[controller.index('    async def _motion_update'):controller.index('    async def async_set_creative')]
    assert '"brightness_pct": brightness' in motion
    assert '"rgb_color": list(color)' not in motion
    assert 'normalized_actual_rgb' in sensor
    assert 'normalized_intended_rgb' in sensor


def test_cinematic_events_do_not_suspend_glowrium_day_program():
    c=(COMPONENT/'controller.py').read_text()
    update=c[c.index('    async def async_update'):c.index('    async def _notify_central')]
    assert 'if self.event == "Off":\n                    if storm or weather == "Storm"' not in update
    assert 'if self.event == "Off":\n                if self.phase in ("Early Night", "Late Night")' not in update
    assert 'Cinematic\n                # events own ColorCast only' in update
    assert 'Keep\n            # recalculating Glowrium' in update
