from Engine.Engine import Engine
from Engine.Physics.Vector2 import Vector2
from Engine.Graphics.MlxDisplay import MlxDisplay
from Engine.Graphics.Components.Circle import Circle
from Engine.Physics.Collider import Collider
from Engine.Physics.Shapes import AABB
from ..MapGeneration import HIGH_RIGHT, Map
from typing import Tuple
from .Ghost import Ghost
from .Behaviours import BlinkyChaseBehaviour
from ..Movement import GHOST_SPEED_CELLS_PER_SECOND
from pathlib import Path

MOVEMENT_SPEED_CELLS_PER_SECOND: float = GHOST_SPEED_CELLS_PER_SECOND
BLINKY_COLOR: int = 0xFFFF0000
COLLIDER_DEBUG_COLOR: int = 0xFFFFFFFF
COLLIDER_SIZE_RATIO: float = 0.8


class Blinky(Ghost):
    """
    Blinky Ghost Class Definition

    Blinky will be the red Ghost, he's behaviour is to chase PacMan
        and try to be in front of him at each moment.
    """

    def __init__(
            self,
            engine: Engine | None = None,
            movement_speed: float = MOVEMENT_SPEED_CELLS_PER_SECOND,
    ) -> None:
        """Init Method of Blinky.

        Args:
            engine (Engine | None): Engine providing the required services.
            movement_speed (float): Movement speed to apply.

        Returns:
            None: This method does not return a value.
        """
        super().__init__(
            movement_speed,
            BlinkyChaseBehaviour(),
            engine=engine,
            sprite_sheet_paths=(
                Path("assets/BlinkySprite/blinkysheet.png"),
                Path("assets/BlinkySprite/blinkysheet.json"),
            ),
        )

    def init_ghost(self, display: MlxDisplay, actual_map: Map) -> None:
        """Init The Ghost position depending of the actual map.

        Args:
            display (MlxDisplay): Display to draw on.
            actual_map (Map): Map containing the current level layout.

        Returns:
            None: This method does not return a value.
        """
        self._origin: Tuple[int, int] = actual_map.corner(HIGH_RIGHT)
        self._width, self._height = actual_map.cell_size
        map_pos_x, map_pos_y = actual_map.grid_origin
        pos_x: int = int(
                map_pos_x + self._origin[0] * self._width
            )
        pos_y: int = int(
                map_pos_y + self._origin[1] * self._height
            )
        self._graphical_shape: Circle = Circle(
                self._width,
                self._height,
                pos_x,
                pos_y,
                BLINKY_COLOR,
            )
        self._collider: Collider = Collider(
                AABB(Vector2(
                    self._width * COLLIDER_SIZE_RATIO / 2,
                    self._height * COLLIDER_SIZE_RATIO / 2,
                    )),
                Vector2(
                    pos_x + self._width / 2,
                    pos_y + self._height / 2,
                    )
                )
        self._sync_graphics_position()
        self.set_path(())
