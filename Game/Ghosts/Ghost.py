from __future__ import annotations

from abc import abstractmethod
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Dict, Tuple, cast

from Engine.Animation import Animation, AnimationHandler
from Engine.Engine import Engine
from Engine.Graphics import MlxDisplay
from Engine.Entity.Entity import Entity
from Engine.Entity.PathFinding import HeuristicType, PathFinding
from Engine.Physics.Collider import Collider
from Engine.Physics.Physics import PhysicsEngine
from Engine.Physics.Shapes import AABB
from Engine.Physics.Vector2 import Vector2
from ..BehaviourHandler.BehaviourHandler import BehaviourHandler
from ..GameState import GameState
from ..MapGeneration.MapNode import MapNode
from ..MapGeneration import Map
from ..Player import Player
from ..Movement import DEFAULT_GHOST_SPEED_CELLS_PER_SECOND
from .Behaviours import (
    Behaviour,
    BehaviourContext,
    EatenBehaviour,
    FleatBehaviour,
    GhostBehaviour,
    MovementResult,
    RecoveryBehaviour,
    TargetPlan,
)

COLLIDER_DEBUG_COLOR: int = 0xFFFFFFFF
COLLIDER_SIZE_RATIO: float = 0.8
DEFAULT_MOVEMENT_SPEED_CELLS_PER_SECOND: float = (
    DEFAULT_GHOST_SPEED_CELLS_PER_SECOND
)
GRID_CENTER_TOLERANCE: float = 1e-6
FLEA_ROAM_RADIUS: int = 5


class Ghost(Entity):
    """Shared movement and path mechanics for the game's ghosts."""

    _width: int
    _height: int

    def __init__(
            self,
            movement_speed: float = DEFAULT_MOVEMENT_SPEED_CELLS_PER_SECOND,
            chase_behaviour: GhostBehaviour | None = None,
            *,
            engine: Engine | None = None,
            sprite_sheet_paths: tuple[Path, Path] | None = None,
    ) -> None:
        """Initialize a ghost with speed measured in map cells per second.

        Args:
            movement_speed (float): Movement speed to apply.
            chase_behaviour (GhostBehaviour | None): Behavior used while
                chasing Pac-Man.
            engine (Engine | None): Engine providing the required services.
            sprite_sheet_paths (tuple[Path, Path] | None): Paths to the ghost
                sprite sheets.

        Returns:
            None: This method does not return a value.
        """
        if movement_speed <= 0:
            raise ValueError("movement_speed must be positive")
        if chase_behaviour is None:
            raise ValueError("chase_behaviour is required")
        self._movement_speed = movement_speed
        self._direction_key = "right"
        self.blink_visible = True
        self.__animation_handler: AnimationHandler | None = None
        if engine is not None and sprite_sheet_paths is not None:
            sprite_sheet = engine.load_sprite_sheet(*sprite_sheet_paths)
            self.__animation_handler = AnimationHandler({
                direction: Animation(sprite_sheet.get_sprite(tag))
                for direction, tag in (
                    ("right", "right"),
                    ("left", "left"),
                    ("up", "up"),
                    ("down", "down"),
                    ("roam", "roam"),
                )
            })
            self.__animation_handler.set_animation(self._direction_key)
            scared_sheet = engine.load_sprite_sheet(
                Path("assets/Ghosts/ghost_scared.png"),
                Path("assets/Ghosts/Ghost_scared.json"),
            )
            self.__animation_handler.add_animation("scared", Animation(
                scared_sheet.get_sprite("scared")
            ))
            dead_sheet = engine.load_sprite_sheet(
                Path("assets/Ghosts/ghost_dead.png"),
                Path("assets/Ghosts/ghost_dead.json"),
            )
            self.__animation_handler.add_animation("dead", Animation(
                dead_sheet.get_sprite("dead")
            ))
        self._origin: Tuple[int, int] = (0, 0)
        self._path: list[MapNode] = []
        self._path_index = 0
        self._target: Tuple[int, int] | None = None
        self._roam_territory: tuple[Tuple[int, int], ...] = ()
        strategies: dict[Behaviour, GhostBehaviour] = {
            Behaviour.CHASE: chase_behaviour,
            Behaviour.FLEAT: FleatBehaviour(),
            Behaviour.DEAD: EatenBehaviour(),
            Behaviour.RECOVERY: RecoveryBehaviour(),
        }
        self._behaviour_handler = BehaviourHandler(strategies)

    @property
    def behaviour(self) -> Behaviour:
        """Return the current ghost behavior state.

        Returns:
            Behaviour: the current ghost behavior state.
        """
        return self._behaviour_handler.behaviour

    @property
    def behaviour_handler(self) -> BehaviourHandler:
        """Return this ghost's strategy dispatcher.

        Returns:
            BehaviourHandler: this ghost's strategy dispatcher.
        """
        return self._behaviour_handler

    @property
    def is_waiting_to_respawn(self) -> bool:
        """Whether an eaten ghost is waiting at home before returning.

        Returns:
            bool: Whether waiting to respawn.
        """
        active_behaviour = self._behaviour_handler.active_behaviour
        return (
            self.behaviour is Behaviour.DEAD
            and isinstance(active_behaviour, EatenBehaviour)
            and active_behaviour.is_waiting_to_respawn
        )

    def change_behaviour(self, behaviour: Behaviour) -> None:
        """Change behavior and discard a path planned for the previous mode.

        Args:
            behaviour (Behaviour): Behavior to activate.

        Returns:
            None: This method does not return a value.
        """
        if self._behaviour_handler.change_behaviour(behaviour):
            self._clear_path()
            self._sync_animation()

    def synchronize_behaviour(self, context: BehaviourContext) -> None:
        """Align a living ghost's mode with Pac-Man's game state.

        Args:
            context (BehaviourContext): State used to choose the behavior
                result.

        Returns:
            None: This method does not return a value.
        """
        if self._behaviour_handler.synchronize(context):
            self._clear_path()
            self._sync_animation()

    def compute_target(self, context: BehaviourContext) -> TargetPlan:
        """Ask the active behavior strategy for a target and path policy.

        Args:
            context (BehaviourContext): State used to choose the behavior
                result.

        Returns:
            TargetPlan: Target and path policy selected by the active behavior.
        """
        self.synchronize_behaviour(context)
        return self._behaviour_handler.compute_target(context)

    def behaviour_context(
            self,
            player: Player | None,
            actual_map: Map,
            game_state: GameState | None = None,
            ghosts: Mapping[str, Ghost] | None = None,
    ) -> BehaviourContext:
        """Build the typed world context consumed by behavior strategies.

        Args:
            player (Player | None): Player to update or inspect.
            actual_map (Map): Map containing the current level layout.
            game_state (GameState | None): Current game state.
            ghosts (Mapping[str, Ghost] | None): Ghosts to update.

        Returns:
            BehaviourContext: World state consumed by behavior strategies.
        """
        return BehaviourContext(
            self, actual_map, player, game_state, ghosts
        )

    def select_target(
            self,
            player: Player,
            actual_map: Map,
            game_state: GameState,
            ghosts: Mapping[str, Ghost] | None = None,
    ) -> Tuple[int, int]:
        """Convenience wrapper around strategy target selection.

        Args:
            player (Player): Player to update or inspect.
            actual_map (Map): Map containing the current level layout.
            game_state (GameState): Current game state.
            ghosts (Mapping[str, Ghost] | None): Ghosts to update.

        Returns:
            Tuple[int, int]: Target cell selected by the active behavior.
        """
        context = self.behaviour_context(
            player, actual_map, game_state, ghosts
        )
        return self.compute_target(context).target

    @property
    def origin(self) -> Tuple[int, int]:
        """Return this ghost's home cell in map coordinates.

        Returns:
            Tuple[int, int]: this ghost's home cell in map coordinates.
        """
        return self._origin

    @property
    def path_complete(self) -> bool:
        """Whether the current route has no remaining waypoints.

        Returns:
            bool: Whether the operation succeeded.
        """
        return self._path_index >= len(self._path)

    @property
    def roam_territory(self) -> tuple[Tuple[int, int], ...]:
        """Return the walkable cells assigned to this ghost for roaming.

        Returns:
            tuple[Tuple[int, int], ...]: the walkable cells assigned to this
                ghost for roaming.
        """
        return self._roam_territory

    def set_roam_territory(
            self, territory: Iterable[Tuple[int, int]]
    ) -> None:
        """Set the cells this ghost may roam while fleeing or recovering.

        Args:
            territory (Iterable[Tuple[int, int]]): Territory where the ghost
                can roam.

        Returns:
            None: This method does not return a value.
        """
        cells = tuple(sorted(set(territory)))
        if not cells:
            raise ValueError("A ghost's roam territory cannot be empty")
        if self.origin not in cells:
            raise ValueError(
                "A ghost's roam territory must include its origin"
            )
        self._roam_territory = cells

    @property
    def movement_speed(self) -> float:
        """Return movement speed in map cells per second.

        Returns:
            float: movement speed in map cells per second.
        """
        return self._movement_speed

    @property
    def collider(self) -> Collider:
        """Return the collider that owns this ghost's world position.

        Returns:
            Collider: the collider that owns this ghost's world position.
        """
        return self._collider

    @property
    def size(self) -> Tuple[int, int]:
        """Return graphical dimensions used for dirty-region redraws.

        Returns:
            Tuple[int, int]: graphical dimensions used for dirty-region
                redraws.
        """
        return self._width, self._height

    def update_layout(
            self, actual_map: Map, grid_position: Vector2
    ) -> None:
        """Resize the ghost while retaining its continuous map position.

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
        self._sync_graphics_position()

    @property
    def direction(self) -> str:
        """Return the last cardinal direction in which this ghost moved.

        Returns:
            str: the last cardinal direction in which this ghost moved.
        """
        return self._direction_key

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

    def draw(self, display: MlxDisplay, debug: bool = False) -> None:
        """Draw the ghost and its debug collider.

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

    def _move(self, delta: Vector2) -> None:
        """Move the ghost and remember the direction of actual travel."""
        super()._move(delta)
        if abs(delta.x) >= abs(delta.y) and delta.x != 0:
            self._direction_key = "right" if delta.x > 0 else "left"
        elif delta.y != 0:
            self._direction_key = "down" if delta.y > 0 else "up"

    @abstractmethod
    def init_ghost(self, display: MlxDisplay, actual_map: Map) -> None:
        """Initialize this ghost's map position, shape, and collider.

        Args:
            display (MlxDisplay): Display to draw on.
            actual_map (Map): Map containing the current level layout.

        Returns:
            None: This method does not return a value.
        """
        ...

    def set_path(self, path: Sequence[MapNode]) -> None:
        """Set the cell-by-cell route consumed by `update_movement`.

        Args:
            path (Sequence[MapNode]): Path to the resource.

        Returns:
            None: This method does not return a value.
        """
        nodes = list(path)
        for first, second in zip(nodes, nodes[1:]):
            column_distance = abs(
                first.coordinate[0] - second.coordinate[0]
            )
            row_distance = abs(first.coordinate[1] - second.coordinate[1])
            if column_distance + row_distance != 1:
                raise ValueError(
                    "Ghost paths must contain cardinally adjacent cells"
                )
        self._path = nodes
        self._path_index = 0

    def _clear_path(self) -> None:
        """Clear the ghost’s current path."""
        self._path = []
        self._path_index = 0
        self._target = None

    def update_movement(
            self,
            actual_map: Map,
            physics: PhysicsEngine,
            delta_time: float,
            game_state: GameState | None = None,
    ) -> None:
        """Update special behavior movement or follow the planned path.

        Args:
            actual_map (Map): Map containing the current level layout.
            physics (PhysicsEngine): Physics service to use.
            delta_time (float): Elapsed time for this update.
            game_state (GameState | None): Current game state.

        Returns:
            None: This method does not return a value.
        """
        if delta_time <= 0:
            return

        self._update_movement(actual_map, physics, delta_time, game_state)
        self._sync_animation()
        if self.__animation_handler is not None:
            self.__animation_handler.update(delta_time)

    def _update_movement(
            self,
            actual_map: Map,
            physics: PhysicsEngine,
            delta_time: float,
            game_state: GameState | None,
    ) -> None:
        """Apply behavior-specific movement and follow the active path."""

        context = BehaviourContext(self, actual_map, game_state=game_state)
        previous_behaviour = self.behaviour
        if game_state is not None:
            self.synchronize_behaviour(context)
        movement: MovementResult = self._behaviour_handler.update_movement(
            context, delta_time
        )
        if self.behaviour is not previous_behaviour:
            self._clear_path()
        if movement.handled:
            return

        if self.path_complete:
            return

        cell_width, cell_height = actual_map.cell_size
        speed_multiplier = (
            game_state.movement_speed if game_state is not None else 1.0
        )
        pixels_per_cell = cell_width
        remaining_distance = (
            self._movement_speed
            * pixels_per_cell
            * speed_multiplier
            * delta_time
        )
        max_step = min(cell_width, cell_height) / 2
        grid_origin_x, grid_origin_y = actual_map.grid_origin
        wall_colliders = actual_map.wall_colliders()

        while (
            remaining_distance > GRID_CENTER_TOLERANCE
            and not self.path_complete
        ):
            center = self._collider.world_position
            waypoint = self._path[self._path_index].coordinate
            target_column, target_row = waypoint
            if not actual_map.is_walkable_cell(target_column, target_row):
                return

            target = Vector2(
                grid_origin_x + (target_column + 0.5) * cell_width,
                grid_origin_y + (target_row + 0.5) * cell_height,
            )
            dx = target.x - center.x
            dy = target.y - center.y
            if (
                abs(dx) > GRID_CENTER_TOLERANCE
                and abs(dy) > GRID_CENTER_TOLERANCE
            ):
                raise ValueError(
                    "Ghost path changes direction away from a cell center"
                )

            distance = abs(dx) + abs(dy)
            if distance <= GRID_CENTER_TOLERANCE:
                self._path_index += 1
                continue

            step = min(remaining_distance, max_step, distance)
            if abs(dx) > GRID_CENTER_TOLERANCE:
                movement_vector = Vector2(step if dx > 0 else -step, 0.0)
            else:
                movement_vector = Vector2(0.0, step if dy > 0 else -step)

            if not self._can_move(movement_vector, physics, wall_colliders):
                return

            self._move(movement_vector)
            remaining_distance -= step
            if step >= distance:
                self._path_index += 1

    def _sync_animation(self) -> None:
        """Select frightened or travel-direction animation for this mode."""
        animation_key: str = ""

        if self.__animation_handler is None:
            return
        if self.behaviour is Behaviour.FLEAT:
            animation_key = "scared"
        elif self.behaviour is Behaviour.DEAD:
            animation_key = "dead"
        else:
            animation_key = self._direction_key
        self.__animation_handler.set_animation(animation_key)

    def compute_path(
            self,
            position: Tuple[int, int],
            target: Tuple[int, int],
            graph: Dict[Tuple[int, int], MapNode],
            allowed_cells: frozenset[Tuple[int, int]] | None = None,
            pathfinding: bool = True,
    ) -> None:
        """Plan a route, optionally restricted by the active strategy.

        Args:
            position (Tuple[int, int]): Position to use.
            target (Tuple[int, int]): Target position to reach.
            graph (Dict[Tuple[int, int], MapNode]): Graph to search.
            allowed_cells (frozenset[Tuple[int, int]] | None): Cells permitted
                during pathfinding.
            pathfinding (bool): Whether to use pathfinding.

        Returns:
            None: This method does not return a value.
        """
        if not pathfinding:
            self.set_path(())
            self._target = target
            return

        target_node = graph.get(target)
        start_node: MapNode | None
        if self._path_index < len(self._path):
            start_node = self._path[self._path_index]
        else:
            start_node = graph.get(position)
        if start_node is None or target_node is None:
            self.set_path(())
            self._target = target
            return

        allowed_nodes = None
        if allowed_cells is not None:
            allowed_nodes = {
                graph[coordinate]
                for coordinate in allowed_cells
                if coordinate in graph
            }
        path = PathFinding.a_star(
            start_node,
            target_node,
            HeuristicType.MANHATTAN,
            allowed_nodes=allowed_nodes,
        )
        self.set_path(cast(list[MapNode], path))
        self._target = target
