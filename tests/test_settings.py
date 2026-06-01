from codex_status_orb.config.settings import OrbSettings, SettingsStore


def test_settings_roundtrip(tmp_path):
    path = tmp_path / "settings.json"
    store = SettingsStore(path)
    settings = OrbSettings(codex_process_names=["Codex.exe"], manual_usage_text="5h resets 12:00")
    store.save(settings)
    loaded = store.load()
    assert loaded.codex_process_names == ["Codex.exe"]
    assert loaded.manual_usage_text == "5h resets 12:00"
