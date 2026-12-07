from Engine.Physics.Vector2 import Vector2
from Engine.Engine import Engine
from Engine.Graphics.MlxDisplay import MlxDisplay
from Engine.Graphics.Components.Circle import Circle
from Engine.Physics.Collider import Collider
from Engine.Physics.Shapes import AABB
from ..MapGeneration import HIGH_LEFT, Map
from typing import Tuple
from pathlib import Path
from .Ghost import Ghost
from .Behaviours import InkyChaseBehaviour
from ..Movement import GHOST_SPEED_CELLS_PER_SECOND

MOVEMENT_SPEED_CELLS_PER_SECOND: float = GHOST_SPEED_CELLS_PER_SECOND
INKY_COLOR: int = 0xFF0000FF
COLLIDER_DEBUG_COLOR: int = 0xFFFFFFFF
COLLIDER_SIZE_RATIO: float = 0.8


class Inky(Ghost):
    """
    Inky Ghost Class Definition

    Inky will be the Blue Ghost, he's behaviour is to chase PacMan
        and try to be in front of him at each moment.
    """

    def __init__(
            self,
            movement_speed: float = MOVEMENT_SPEED_CELLS_PER_SECOND,
            *,
            engine: Engine | None = None,
    ) -> None:
        """Init Method of Inky.

        Args:
            movement_speed (float): Movement speed to apply.
            engine (Engine | None): Engine providing the required services.

        Returns:
            None: This method does not return a value.
        """
        super().__init__(
            movement_speed,
            InkyChaseBehaviour(),
            engine=engine,
            sprite_sheet_paths=(
                Path("assets/InkySprite/inkysheet.png"),
                Path("assets/InkySprite/inkysheet.json"),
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
        self._origin: Tuple[int, int] = actual_map.corner(HIGH_LEFT)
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
                INKY_COLOR,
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

    def retarget(
            self,
            target: Tuple[int, int],
            blinky_pos: Tuple[int, int],
            actual_map: Map,
    ) -> Tuple[int, int]:
        """Compatibility wrapper for Inky's chase strategy retargeting.

        Args:
            target (Tuple[int, int]): Target position to reach.
            blinky_pos (Tuple[int, int]): Blinky’s position on the map.
            actual_map (Map): Map containing the current level layout.

        Returns:
            Tuple[int, int]: Reflected target cell, clamped to a walkable cell.
        """
        return InkyChaseBehaviour.retarget(target, blinky_pos, actual_map)
