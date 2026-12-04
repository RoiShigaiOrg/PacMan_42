from Engine.Physics.Vector2 import Vector2
from Engine.Engine import Engine
from Engine.Graphics.MlxDisplay import MlxDisplay
from Engine.Graphics.Components.Circle import Circle
from Engine.Physics.Collider import Collider
from Engine.Physics.Shapes import AABB
from ..MapGeneration import LOW_RIGHT, Map
from typing import Tuple
from pathlib import Path
from .Ghost import Ghost
from .Behaviours import PinkyChaseBehaviour
from ..Movement import GHOST_SPEED_CELLS_PER_SECOND

MOVEMENT_SPEED_CELLS_PER_SECOND: float = GHOST_SPEED_CELLS_PER_SECOND
PINKY_COLOR: int = 0xFFFF00FF
COLLIDER_DEBUG_COLOR: int = 0xFFFFFFFF
COLLIDER_SIZE_RATIO: float = 0.8


class Pinky(Ghost):
    """
    Pinky Ghost Class Definition

    Pinky will be the Pink Ghost, he's behaviour is to chase PacMan
        and try to be in front of him at each moment.
    """

    def __init__(
            self,
            movement_speed: float = MOVEMENT_SPEED_CELLS_PER_SECOND,
            *,
            engine: Engine | None = None,
    ) -> None:
        """Init Method of Pinky.

        Args:
            movement_speed (float): Movement speed to apply.
            engine (Engine | None): Engine providing the required services.

        Returns:
            None: This method does not return a value.
        """
        super().__init__(
            movement_speed,
            PinkyChaseBehaviour(),
            engine=engine,
            sprite_sheet_paths=(
                Path("assets/Pinky/Pinkysheet.png"),
                Path("assets/Pinky/Pinkysheet.json"),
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
        self._origin: Tuple[int, int] = actual_map.corner(LOW_RIGHT)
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
                PINKY_COLOR,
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
