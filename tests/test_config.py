import tempfile
from pathlib import Path

from audionyx.config.settings import load_config, save_config, Settings
from audionyx.config.defaults import DEFAULT_CONFIG


class TestConfig:
    def test_load_defaults(self):
        config = load_config(config_path="/nonexistent/path/audionyx.yaml")
        assert config["visualizer"]["mode"] == "spectrum"
        assert config["audio"]["chunk_size"] == 2048

    def test_save_and_load_config(self, tmp_path):
        config_path = str(tmp_path / "audionyx.yaml")
        save_config(DEFAULT_CONFIG, config_path=config_path)

        loaded = load_config(config_path=config_path)
        assert loaded["visualizer"]["mode"] == DEFAULT_CONFIG["visualizer"]["mode"]
        assert loaded["ble"]["auto_connect"] == DEFAULT_CONFIG["ble"]["auto_connect"]

    def test_settings_properties(self):
        settings = Settings(config=DEFAULT_CONFIG.copy())
        assert settings.audio["chunk_size"] == 2048
        assert settings.visualizer["mode"] == "spectrum"
        assert settings.ble["char_uuid"] == "0000fff3-0000-1000-8000-00805f9b34fb"
        assert settings.debug is False

    def test_settings_update(self):
        settings = Settings(config=DEFAULT_CONFIG.copy())
        settings.update({"visualizer": {"mode": "pulse"}})
        assert settings.visualizer["mode"] == "pulse"
        # Other values should be preserved
        assert settings.visualizer["fps"] == 120

    def test_deep_merge_preserves_nested(self):
        settings = Settings(config=DEFAULT_CONFIG.copy())
        settings.update({"ble": {"address": "AA:BB:CC:DD:EE:FF"}})
        assert settings.ble["address"] == "AA:BB:CC:DD:EE:FF"
        assert settings.ble["char_uuid"] == "0000fff3-0000-1000-8000-00805f9b34fb"
