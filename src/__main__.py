from Game.PacMan import PacMan
from pathlib import Path
import sys

try:
    if len(sys.argv) != 2:
        raise ValueError("Error: must provide config file in argument")
    PacMan(Path(sys.argv[1])).run()
except (Exception, KeyboardInterrupt) as e:
    print(e)
    sys.exit()
