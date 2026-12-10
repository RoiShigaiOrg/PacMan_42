import runpy
from pathlib import Path
from typing import Any


_ENTRYPOINT: dict[str, Any] = runpy.run_path(
    str(Path(__file__).parents[1] / "pac-man.py")
)
_CONFIG_PATH = _ENTRYPOINT["_config_path"]


def test_frozen_launch_defaults_to_config_next_to_executable(
        tmp_path: Path,
) -> None:
    assert _CONFIG_PATH([], True, tmp_path) == tmp_path / "config.json"


def test_frozen_relative_config_argument_is_package_relative(
        tmp_path: Path,
) -> None:
    assert _CONFIG_PATH(["custom.json"], True, tmp_path) == (
        tmp_path / "custom.json"
    )
