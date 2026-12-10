from pathlib import Path

import pytest

from Engine.FileManager.JsonHandler import JsonHandler
from Game.Loader.GameConfig import GameConfigLoader


VALID_CONFIG = {
    "dimension": [1920, 1080],
    "available_dimension": {"1080": [1920, 1080]},
    "UP": 122,
    "DOWN": 115,
    "LEFT": 113,
    "RIGHT": 100,
    "debug": False,
    "pacgum_points": 10,
    "super_points": 50,
    "ghost_points": 200,
    "lives": 3,
    "level_time": 120,
    "extra_life": 10000,
    "step_level": 3,
    "speed_increase": 0.1,
    "max_speed": 3.0,
    "power_duration": 10.0,
    "death_recovery_duration": 3.0,
    "max_ghost_combo": 3,
    "max_level": 10,
}


def test_loader_stores_updated_config_without_removing_comments(
        tmp_path: Path,
) -> None:
    path = tmp_path / "config.json"
    source = JsonHandler.dumps(VALID_CONFIG)
    source = source.replace(
        '    "UP": 122,',
        '    # preserve the key-binding note\n    "UP": 122,',
    )
    path.write_text(source, encoding="utf-8")
    loader = GameConfigLoader(path)

    config = loader.load()
    config.UP = 105
    loader.store()

    saved = path.read_text(encoding="utf-8")
    assert "# preserve the key-binding note" in saved
    assert JsonHandler.load(path)["UP"] == 105


def test_loader_ignore_unknown_config_fields(tmp_path: Path) -> None:
    path = tmp_path / "config.json"
    config = {**VALID_CONFIG, "unexpected_key": True}
    JsonHandler.dump(config, path)
    loader = GameConfigLoader(path)

    loaded = loader.load()

    assert not hasattr(loaded, "unexpected_key")
    assert loaded.lives == VALID_CONFIG["lives"]


def test_loader_rejects_non_json_file_extension(tmp_path: Path) -> None:
    path = tmp_path / "config.txt"

    with pytest.raises(ValueError, match="expected .json"):
        GameConfigLoader(path)
