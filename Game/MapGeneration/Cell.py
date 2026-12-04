from Engine.Graphics import MlxDisplay
from Engine.Graphics import Rect
from Engine.Physics.Collider import Collider
from Engine.Physics.Shapes import AABB
from Engine.Physics.Vector2 import Vector2
from Engine.Sprite import Sprite
from typing import Tuple


class Cell():
    """Class composing the map: coordinates and state"""

    def __init__(self, coordinate: Tuple[int, int], walkable: bool):
        """Initialize the Cell.

        Args:
            coordinate (Tuple[int, int]): Coordinate to use.
            walkable (bool): Whether the cell can be traversed.
        """
        self.coordinate: Tuple[int, int] = coordinate
        self.walkable: bool = walkable
        self.__rect: Rect | None = None
        self.__collider: Collider | None = None

    def draw(
            self,
            display: MlxDisplay,
            pos_x: int, pos_y: int,
            width: int, height: int,
            wall_sprite: Sprite | None = None,
    ) -> None:
        """Draw method of the Cell Object.

        Args:
            display (MlxDisplay): Display to draw on.
            pos_x (int): Horizontal position.
            pos_y (int): Vertical position.
            width (int): Width in pixels.
            height (int): Height in pixels.
            wall_sprite (Sprite | None): Sprite used to draw walls.

        Returns:
            None: This method does not return a value.
        """
        color = (
            0xFF000000
            if self.walkable or wall_sprite is not None
            else 0xFF0000FF
        )
        if not self.__rect:
            self.__rect = Rect(width, height, pos_x, pos_y, color)
        else:
            self.__rect.update_size(width, height)
            self.__rect.update_pos(pos_x, pos_y)
            self.__rect.update_color(color)
        self.__rect.fill(display)
        if wall_sprite is not None:
            wall_sprite.draw(display, (pos_x, pos_y), (width, height))
        elif self.__collider:
            self.__collider.debug_draw(display, 0xFFFFFFFF)

    def set_collider(
            self,
            pos_x: int, pos_y: int,
            width: int, height: int) -> None:
        """Create a Collider for the cell if needed.

        Args:
            pos_x (int): Horizontal position.
            pos_y (int): Vertical position.
            width (int): Width in pixels.
            height (int): Height in pixels.

        Returns:
            None: This method does not return a value.
        """
        if self.walkable:
            self.__collider = None
            return
        self.__collider = Collider(
                AABB(Vector2(
                    (width / 2), (height / 2))),
                Vector2(
                    pos_x + width / 2, pos_y + height / 2)
            )

    @property
    def collider(self) -> Collider | None:
        """Return the blocking collider, if this cell has one.

        Returns:
            Collider | None: the blocking collider, if this cell has one.
        """
        return self.__collider
