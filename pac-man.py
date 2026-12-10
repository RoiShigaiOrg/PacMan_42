import os
from Game.PacMan import PacMan
from pathlib import Path
import sys


def _config_path(
        arguments: list[str], frozen: bool, executable_dir: Path
) -> Path:
    """Resolve the configuration path for source and packaged launches."""
    if frozen:
        if len(arguments) > 1:
            raise ValueError("Expected at most one config file argument")
        config_path = Path(arguments[0]) if arguments else Path("config.json")
        if not config_path.is_absolute():
            config_path = executable_dir / config_path
        return config_path

    return Path(arguments[0])


if __name__ == "__main__":
    try:
        if len(sys.argv[1:]) != 1:
            raise ValueError(
                    "Error: must provide only config file in argument"
                )
        frozen = bool(getattr(sys, "frozen", False))
        executable_dir = Path(sys.executable).resolve().parent
        config_path = _config_path(sys.argv[1:], frozen, executable_dir)
        if frozen:
            os.chdir(executable_dir)
        PacMan(config_path).run()
    except (Exception, KeyboardInterrupt) as e:
        print(e)
        sys.exit()
