from __future__ import annotations

import math
from typing import Tuple

from Engine.Engine import Engine
from Engine.Graphics import Circle, MlxDisplay
from Engine.Animation import Animation, AnimationHandler
from Engine.InputHandler.InputHandler import InputHandler
from Engine.Physics.Collider import Collider
from Engine.Physics.Physics import PhysicsEngine
from Engine.Physics.Shapes import AABB
from Engine.Physics.Vector2 import Vector2
from Engine.Entity.Entity import Entity
from ..MapGeneration import Map
from ..Movement import PLAYER_SPEED_CELLS_PER_SECOND
from pathlib import Path


MOVEMENT_SPEED_CELLS_PER_SECOND: float = PLAYER_SPEED_CELLS_PER_SECOND
PLAYER_COLOR: int = 0xFFFFFF00
COLLIDER_DEBUG_COLOR: int = 0xFFFF0000
COLLIDER_SIZE_RATIO: float = 0.8
GRID_CENTER_TOLERANCE: float = 1e-6

_DIRECTION_KEYS: tuple[tuple[str, Vector2], ...] = (
    ("UP", Vector2(0.0, -1.0)),
    ("LEFT", Vector2(-1.0, 0.0)),
    ("DOWN", Vector2(0.0, 1.0)),
    ("RIGHT", Vector2(1.0, 0.0)),
)


class Player(Entity):
    """
    Player Class Definition

    Define the player whithin the game. Containing:
        - Physical Shape for collision handling with walls
        - Graphical Shape | Sprite for visual representation
        - Position Data for movements
        - Behaviours Data to indicate to the Gamestate how others will
            behave depending of the Game rules.
        - InputHandling from the user to update character position
    """

    def __init__(
            self,
            engine: Engine,
            movement_speed: float = MOVEMENT_SPEED_CELLS_PER_SECOND
    ) -> None:
        """Initialize the player with speed in map cells per second.

        Args:
            engine (Engine): Engine providing the required services.
            movement_speed (float): Movement speed to apply.

        Returns:
            None: This method does not return a value.
        """
        if movement_speed <= 0:
            raise ValueError("movement_speed must be positive")
        self.__engine = engine
        self._movement_speed = movement_speed
        self._direction = Vector2(0.0, 0.0)
        self._requested_direction: Vector2 | None = None
        self.blink_visible = True
        sprite_sheet = engine.load_sprite_sheet(
            Path("assets/PacManSprite/pacman-sprites-sheet.png"),
            Path("assets/PacManSprite/pacman-sprites.json"),
        )
        player_animations = {
            direction: Animation(sprite_sheet.get_sprite(tag))
            for direction, tag in (
                ("right", "walk_right"),
                ("left", "walk_left"),
                ("up", "walk_up"),
                ("down", "walk_down"),
            )
        }
        self._super: bool = False
        animation_handler = AnimationHandler(player_animations)
        dead_sheet = engine.load_sprite_sheet(
                Path("assets/PacManSprite/pacman-death.png"),
                Path("assets/PacManSprite/pacman-death.json"),
            )
        animation_handler.add_animation("dead", Animation(
            dead_sheet.get_sprite("dead"),
            loop=False
        ))
        self.__animation_handler = animation_handler
        if self.__animation_handler is not None:
            self.__animation_handler.set_animation("right")

    def InitPlayer(
            self,
            display: MlxDisplay,
            actual_map: Map,
    ) -> None:
        """Init Methode for the Player.

        Args:
            display (MlxDisplay): Display to draw on.
            actual_map (Map): Map containing the current level layout.

        Returns:
            None: This method does not return a value.
        """
        map_center: Tuple[int, int] = actual_map.center()
        self._width, self._height = actual_map.cell_size
        map_pos_x, map_pos_y = actual_map.grid_origin
        pos_x: int = int(
                map_pos_x + map_center[0] * self._width
            )
        pos_y: int = int(
                map_pos_y + map_center[1] * self._height
            )
        self.__origin: Tuple[int, int] = (
                pos_x, pos_y
            )
        self._graphical_shape: Circle = Circle(
                self._width,
                self._height,
                pos_x,
                pos_y,
                PLAYER_COLOR,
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

    @property
    def super(self) -> bool:
        """Getter Property for Player State.

        Returns:
            bool: Whether the operation succeeded.
        """
        return self._super

    @super.setter
    def super(self, value: bool) -> None:
        """Setter Property for Player State.

        Args:
            value (bool): Value to apply or return.

        Returns:
            None: This method does not return a value.
        """
        self._super = value

    @property
    def collider(self) -> Collider:
        """Return the collider that owns the Player's world-space position.

        Returns:
            Collider: the collider that owns the Player's world-space position.
        """
        return self._collider

    @property
    def direction(self) -> Vector2:
        """Return the direction the Player is currently travelling.

        Returns:
            Vector2: the direction the Player is currently travelling.
        """
        return self._direction

    @property
    def visual_state(self) -> tuple[str, int] | None:
        """Return the active animation and frame for render invalidation.

        Returns:
            tuple[str, int] | None: the active animation and frame for render
                invalidation.
        """
        if self.__animation_handler is None:
            return None
        return (
            self.__animation_handler.current_key,
            self.__animation_handler.current_frame_index,
        )

    @property
    def size(self) -> Tuple[int, int]:
        """Return the graphical and collider dimensions of the Player.

        Returns:
            Tuple[int, int]: the graphical and collider dimensions of the
                Player.
        """
        return self._width, self._height

    def update_layout(
            self, actual_map: Map, grid_position: Vector2
    ) -> None:
        """Resize the player while retaining its continuous map position.

        Args:
            actual_map (Map): Map containing the current level layout.
            grid_position (Vector2): Position within the grid.

        Returns:
            None: This method does not return a value.
        """
        self._width, self._height = actual_map.cell_size
        self._collider.shape = AABB(Vector2(
            self._width * COLLIDER_SIZE_RATIO / 2,
            self._height * COLLIDER_SIZE_RATIO / 2,
        ))
        self._collider.position = (
            actual_map.grid_to_world_position(grid_position)
            - self._collider.offset
        )
        self._graphical_shape.update_size((self._width, self._height))

        map_center = actual_map.center()
        origin_center = actual_map.grid_to_world_position(Vector2(
            map_center[0] + 0.5,
            map_center[1] + 0.5,
        ))
        self.__origin = (
            round(origin_center.x - self._width / 2),
            round(origin_center.y - self._height / 2),
        )
        self._sync_graphics_position()

    def set_to_origin(self) -> None:
        """Reset the Player position to the origin of the map.

        Returns:
            None: This method does not return a value.
        """
        self.position = self.__origin

    def update_direction(
            self,
            inputs: InputHandler,
            actual_map: Map,
            physics: PhysicsEngine,
            delta_time: float,
            speed_multiplier: float = 1.0,
    ) -> None:
        """Buffer directional input and move when the physics query permits it.

        Args:
            inputs (InputHandler): Input values to process.
            actual_map (Map): Map containing the current level layout.
            physics (PhysicsEngine): Physics service to use.
            delta_time (float): Elapsed time for this update.
            speed_multiplier (float): Movement speed multiplier.

        Returns:
            None: This method does not return a value.
        """
        self.__capture_requested_direction(inputs)
        if delta_time <= 0:
            self.__sync_animation()
            return

        if speed_multiplier <= 0:
            raise ValueError("speed_multiplier must be positive")
        pixels_per_cell = actual_map.cell_size[0]
        if not self._super:
            remaining_distance = (
                self._movement_speed
                * pixels_per_cell
                * speed_multiplier
                * delta_time
            )
        else:
            remaining_distance = (
                1.2
                * self._movement_speed
                * pixels_per_cell
                * speed_multiplier
                * delta_time
            )

        max_step = min(self._width, self._height) / 2
        wall_colliders = actual_map.wall_colliders()
        grid_origin = actual_map.grid_origin
        cell_size = actual_map.cell_size

        while remaining_distance > GRID_CENTER_TOLERANCE:
            requested = self._requested_direction
            center = self._collider.world_position
            at_cell_center = actual_map.is_cell_centered(
                center, GRID_CENTER_TOLERANCE
            )

            if at_cell_center and requested is not None:
                if actual_map.next_cell_is_walkable(center, requested):
                    self._direction = requested
                    self._requested_direction = None

            if self._direction.length_squared() == 0:
                break

            if at_cell_center and not actual_map.next_cell_is_walkable(
                    center, self._direction):
                self._direction = Vector2(0.0, 0.0)
                break

            step = min(
                remaining_distance,
                max_step,
                abs(self._distance_to_next_grid_center(
                    self._direction, grid_origin, cell_size
                )),
            )
            if step <= GRID_CENTER_TOLERANCE:
                break

            current_delta = self._direction * step
            if not self._can_move(current_delta, physics, wall_colliders):
                self._direction = Vector2(0.0, 0.0)
                break
            self._move(current_delta)
            remaining_distance -= step

        self.__sync_animation()
        if self.__animation_handler is not None:
            self.__animation_handler.update(delta_time)

    def __sync_animation(self) -> None:
        """Select the travel animation, defaulting to right at rest."""
        if self.__animation_handler is None:
            return
        if self._direction.x > 0:
            animation_key = "right"
        elif self._direction.x < 0:
            animation_key = "left"
        elif self._direction.y < 0:
            animation_key = "up"
        elif self._direction.y > 0:
            animation_key = "down"
        else:
            animation_key = "right"
        self.__animation_handler.set_animation(animation_key)

    def _distance_to_next_grid_center(
            self,
            direction: Vector2,
            grid_origin: Tuple[int, int],
            cell_size: Tuple[int, int],
    ) -> float:
        """Return signed distance to the next cell center along travel."""
        center = self._collider.world_position
        if direction.x != 0:
            coordinate = center.x
            origin = grid_origin[0]
            size = cell_size[0]
            travel_sign = direction.x
        else:
            coordinate = center.y
            origin = grid_origin[1]
            size = cell_size[1]
            travel_sign = direction.y

        first_center = origin + size / 2
        center_index = (coordinate - first_center) / size
        if travel_sign > 0:
            target_index = math.floor(center_index + 1e-9) + 1
        else:
            target_index = math.ceil(center_index - 1e-9) - 1
        target: float = first_center + target_index * size
        return float(target - coordinate)

    def __capture_requested_direction(self, inputs: InputHandler) -> None:
        """Remember the newest pressed or held direction until it can turn."""
        pressed = next(
            (direction for config_key, direction in _DIRECTION_KEYS
             if inputs.was_key_pressed(
                 self.__engine.get_config_key(config_key)
             )),
            None,
        )
        if pressed is not None:
            self._requested_direction = pressed
            return

        held = next(
            (direction for config_key, direction in _DIRECTION_KEYS
             if inputs.is_key_down(
                 self.__engine.get_config_key(config_key)
             )),
            None,
        )
        if held is not None:
            self._requested_direction = held

    def draw(self, display: MlxDisplay, debug: bool = False) -> None:
        """Draw the animated Player and its debug collider.

        Args:
            display (MlxDisplay): Display to draw on.
            debug (bool): Whether to enable debug output.

        Returns:
            None: This method does not return a value.
        """
        if self.blink_visible:
            if self.__animation_handler is None:
                self._graphical_shape.fill(display)
            else:
                self.__animation_handler.draw(
                    display, self.position, self.size
                )
        if debug:
            self._collider.debug_draw(display, COLLIDER_DEBUG_COLOR)

    def set_dead(self) -> None:
        """ Set the Player to his dead animation. """
        self.__animation_handler.set_animation("dead")

    def update_dead_animation(self, delta_time: float) -> None:
        """Advance the death animation without processing player movement."""
        self.__animation_handler.update(delta_time)

    def dead_animation_end(self) -> bool:
        """ Check if the Dead Animation has finish or not. """
        return self.__animation_handler.last_frame()
