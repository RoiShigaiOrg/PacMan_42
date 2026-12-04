from abc import ABC, abstractmethod
from typing import Protocol, Tuple
from ..Physics.Vector2 import Vector2
from ..Physics.Physics import PhysicsEngine
from ..Physics.Collider import Collider
from ..Graphics.MlxDisplay import MlxDisplay


class _PositionableShape(Protocol):
    """Graphical shape interface needed to keep an entity in sync."""

    def fill(self, display: MlxDisplay) -> None:
        """Draw the shape on a display."""
        ...

    def update_pos(self, pos_x: int, pos_y: int) -> None:
        """Set the entity’s position.

        Args:
            pos_x (int): Horizontal position.
            pos_y (int): Vertical position.

        Returns:
            None: This method does not return a value.
        """
        ...

    def update_size(self, size: Tuple[int, int]) -> None:
        """Set the entity’s dimensions.

        Args:
            size (Tuple[int, int]): Dimensions to use.

        Returns:
            None: This method does not return a value.
        """
        ...


class Entity(ABC):
    """
        Entity Abstract Class

        The Entity Class serve as a boase to represent any
            movable entity present in the project (Player, Ghost)
    """

    _collider: Collider
    _width: int
    _height: int
    _graphical_shape: _PositionableShape

    @abstractmethod
    def draw(self, display: MlxDisplay) -> None:
        """Draw Method of the Entity Class.

        Args:
            display (MlxDisplay): Display to draw on.

        Returns:
            None: This method does not return a value.
        """
        ...

    @property
    def coord(self) -> tuple[int, int]:
        """Getter method for the Object position.

        Returns:
            tuple[int, int]: Entity position in map coordinates.
        """
        return self._coord

    @coord.setter
    def coord(self, coord: tuple[int, int]) -> None:
        """Setter method for the Object position.

        Args:
            coord (tuple[int, int]): Coordinate to use.

        Returns:
            None: This method does not return a value.
        """
        self._coord = coord

    @property
    def name(self) -> str:
        """Getter method for the Object Name.

        Returns:
            str: Name of the entity's class.
        """
        return type(self).__name__

    @property
    def position(self) -> Tuple[int, int]:
        """Return the graphical top-left position derived from the collider.

        Returns:
            Tuple[int, int]: the graphical top-left position derived from the
                collider.
        """
        center = self._collider.world_position
        return (
            round(center.x - self._width / 2),
            round(center.y - self._height / 2),
        )

    @position.setter
    def position(self, value: Tuple[int, int]) -> None:
        """Set the graphic position and move the authoritative collider.

        Args:
            value (Tuple[int, int]): Value to apply or return.

        Returns:
            None: This method does not return a value.
        """
        world_center = Vector2(
            value[0] + self._width / 2,
            value[1] + self._height / 2,
        )
        self._collider.position = world_center - self._collider.offset
        self._sync_graphics_position()

    def _can_move(
            self,
            delta: Vector2,
            physics: PhysicsEngine,
            wall_colliders: tuple[Collider, ...],
    ) -> bool:
        """Check whether the entity can move by the given offset."""
        can_move: bool = physics.can_move(
            self._collider, delta, *wall_colliders
        )
        return can_move

    def _move(self, delta: Vector2) -> None:
        """Apply an accepted displacement and keep the graphic in sync."""
        self._collider.position = self._collider.position + delta
        self._sync_graphics_position()

    def _sync_graphics_position(self) -> None:
        """Place the integer-pixel graphic around the collider's center."""
        center = self._collider.world_position
        self._graphical_shape.update_pos(
            round(center.x - self._width / 2),
            round(center.y - self._height / 2),
        )
