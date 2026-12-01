from pathlib import Path

from Engine.FileManager.Loader.ConfigLoader import ConfigLoader
from Engine.FileManager.JsonHandler import JsonHandler


def test_engine_config_loader_saves_values_and_keeps_comments(
        tmp_path: Path,
) -> None:
    path = tmp_path / "engine-config.json"
    path.write_text(
        "# engine preferences\n"
        "{\n"
        '    "dimension": [1920, 1080],\n'
        '    "available_dimension": {"1080": [1920, 1080]},\n'
        '    "UP": 122,\n'
        '    "DOWN": 115,\n'
        '    "LEFT": 113,\n'
        '    "RIGHT": 100,\n'
        "    # debug output preference\n"
        '    "debug": false\n'
        "}\n",
        encoding="utf-8",
    )
    loader = ConfigLoader(path)

    config = loader.load()
    config.debug = True
    loader.store()

    saved = path.read_text(encoding="utf-8")
    assert "# engine preferences" in saved
    assert "# debug output preference" in saved
    assert JsonHandler.load(path)["debug"] is True
