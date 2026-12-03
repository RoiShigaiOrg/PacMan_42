from Game.PacMan import PacMan
from pathlib import Path
import sys
import os

if getattr(sys, "frozen", False):
    os.chdir(Path(sys.executable).resolve().parent)

try:
    PacMan(Path(".config.json")).run()

except (KeyboardInterrupt):
    sys.exit(0)
except (Exception) as error:
    print(f"PacMan_42: {error}", file=sys.stderr)
    sys.exit(1)
