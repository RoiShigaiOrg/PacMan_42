from __future__ import annotations

import pytest

from Engine.Physics import AABB, Collider, PhysicsEngine, Vector2
from Engine.Graphics import MlxDisplay
from Game.GameState import PacManState
from Game.Ghosts.Behaviours import BlinkyChaseBehaviour
from Game.Ghosts.Ghost import Behaviour, Ghost
from Game.MapGeneration.Cell import Cell
from Game.MapGeneration.MapGeneration import Map
from Game.MapGeneration.MapNode import MapNode
from Game.GameState.ArcadeMode import ArcadeMode
from Game.Ghosts.Behaviours.ModeBehaviours import (
    RETURNING_GHOST_SPEED_CELLS_PER_SECOND,
)
from Game.Movement import (
    CELL_SIZE_AT_1080P,
    DEFAULT_GHOST_SPEED_CELLS_PER_SECOND,
    GHOST_SPEED_CELLS_PER_SECOND,
)
from game_engine_stub import FakeGameEngine


class FakeShape:
    def __init__(self) -> None:
        self.size = (10, 10)

    def update_pos(self, _x: int, _y: int) -> None:
        pass

    def update_size(self, size: tuple[int, int]) -> None:
        self.size = size

    def fill(self, _display: MlxDisplay) -> None:
        pass


class MovementGhost(Ghost):
    def __init__(self, movement_speed: float = 1.0) -> None:
        super().__init__(movement_speed, BlinkyChaseBehaviour())
        self._width = 10
        self._height = 10
        self._graphical_shape = FakeShape()
        self._collider = Collider(
            AABB(Vector2(4.0, 4.0)), Vector2(15.0, 25.0)
        )

    def init_ghost(self, _display: MlxDisplay, _actual_map: Map) -> None:
        pass

    def _chase(self, target: tuple[int, int]) -> tuple[int, int]:
        return target

    def _fleat(self, target: tuple[int, int]) -> tuple[int, int]:
        return target

    def _dead(self, target: tuple[int, int]) -> tuple[int, int]:
        return target


class MissingChaseGhost(Ghost):
    def init_ghost(self, _display: MlxDisplay, _actual_map: Map) -> None:
        pass


def test_ghost_requires_a_chase_behavior() -> None:
    with pytest.raises(ValueError, match="chase_behaviour is required"):
        MissingChaseGhost()


def make_map(walkability: list[list[bool]]) -> Map:
    actual_map = Map.__new__(Map)
    actual_map.height = len(walkability)
    actual_map.width = len(walkability[0])
    actual_map.grid = [
        [
            Cell((column, row), walkable)
            for column, walkable in enumerate(row_values)
        ]
        for row, row_values in enumerate(walkability)
    ]
    actual_map.set_colliders(
        10, 20, actual_map.width * 10, actual_map.height * 10
    )
    return actual_map


def nodes(*coordinates: tuple[int, int]) -> list[MapNode]:
    return [MapNode(coordinate) for coordinate in coordinates]


def test_ghost_follows_turns_and_uses_remaining_frame_distance() -> None:
    actual_map = make_map([[True, True], [True, True]])
    ghost = MovementGhost(movement_speed=1.0)
    ghost.compute_path((0, 0), (1, 1), actual_map.build_graph())

    ghost.update_movement(actual_map, PhysicsEngine(), 2.0)

    assert ghost.collider.world_position == Vector2(25.0, 35.0)
    assert ghost.position == (20, 30)


def test_ghost_moves_smoothly_toward_next_cell_center() -> None:
    actual_map = make_map([[True, True]])
    ghost = MovementGhost(movement_speed=1.0)
    ghost.set_path(nodes((0, 0), (1, 0)))

    ghost.update_movement(actual_map, PhysicsEngine(), 0.25)

    assert ghost.collider.world_position == Vector2(17.5, 25.0)


def test_game_speed_multiplier_scales_ghost_path_movement() -> None:
    actual_map = make_map([[True, True]])
    ghost = MovementGhost(movement_speed=1.0)
    ghost.set_path(nodes((0, 0), (1, 0)))
    game_state = ArcadeMode(FakeGameEngine())
    game_state.speed = 2.0

    ghost.update_movement(actual_map, PhysicsEngine(), 0.25, game_state)

    assert ghost.collider.world_position == Vector2(20.0, 25.0)


def test_ghost_layout_update_preserves_cell_speed_position_and_path() -> None:
    actual_map = make_map([[True, True], [True, True]])
    ghost = MovementGhost(movement_speed=10.0)
    ghost.set_path(nodes((0, 0), (1, 0)))
    grid_position = actual_map.world_to_grid_position(
        ghost.collider.world_position
    )
    actual_map.set_colliders(20, 30, 40, 40)

    ghost.update_layout(actual_map, grid_position)

    assert ghost.collider.world_position == Vector2(30.0, 40.0)
    assert ghost.size == (20, 20)
    assert ghost._graphical_shape.size == (20, 20)
    assert ghost.movement_speed == 10.0
    assert ghost.path_complete is False

    ghost.update_movement(actual_map, PhysicsEngine(), 0.05)
    assert ghost.collider.world_position.x == 40.0
    assert (ghost.collider.world_position.x - 30.0) / 20 == 0.5


def test_ghost_layout_round_trip_keeps_cell_speed() -> None:
    actual_map = make_map([[True, True], [True, True]])
    ghost = MovementGhost(movement_speed=10.0)
    grid_position = actual_map.world_to_grid_position(
        ghost.collider.world_position
    )

    actual_map.set_colliders(20, 30, 40, 40)
    ghost.update_layout(actual_map, grid_position)
    assert ghost.movement_speed == 10.0

    actual_map.set_colliders(10, 20, 20, 20)
    ghost.update_layout(actual_map, grid_position)

    assert ghost.movement_speed == 10.0


def test_default_ghost_speed_matches_1080p_pixel_speed() -> None:
    assert (
        DEFAULT_GHOST_SPEED_CELLS_PER_SECOND * CELL_SIZE_AT_1080P
        == 160.0
    )


def test_ghost_speed_matches_1080p_pixel_speed() -> None:
    assert GHOST_SPEED_CELLS_PER_SECOND * CELL_SIZE_AT_1080P == 100.0
    assert (
        RETURNING_GHOST_SPEED_CELLS_PER_SECOND * CELL_SIZE_AT_1080P
        == 140.0
    )


def test_ghost_does_not_enter_a_non_walkable_waypoint() -> None:
    actual_map = make_map([[True, False]])
    ghost = MovementGhost()
    ghost.set_path(nodes((0, 0), (1, 0)))

    ghost.update_movement(actual_map, PhysicsEngine(), 1.0)

    assert ghost.collider.world_position == Vector2(15.0, 25.0)


def test_ghost_path_must_use_cardinally_adjacent_cells() -> None:
    ghost = MovementGhost()

    with pytest.raises(ValueError, match="cardinally adjacent"):
        ghost.set_path(nodes((0, 0), (1, 1)))


def test_ghost_rejects_non_positive_movement_speed() -> None:
    with pytest.raises(ValueError, match="movement_speed must be positive"):
        MovementGhost(0.0)


def test_dead_ghost_returns_directly_through_walls_to_origin() -> None:
    actual_map = make_map([
        [True, False, False],
        [False, False, False],
        [False, False, True],
    ])
    ghost = MovementGhost()
    ghost._origin = (2, 2)
    ghost.change_behaviour(Behaviour.DEAD)

    ghost.update_movement(actual_map, PhysicsEngine(), 1.0)

    assert ghost.collider.world_position == Vector2(35.0, 45.0)


def test_game_speed_multiplier_scales_dead_ghost_return_movement() -> None:
    actual_map = make_map([
        [True, False, False],
        [False, False, False],
        [False, False, True],
    ])
    ghost = MovementGhost()
    ghost._origin = (2, 2)
    ghost.change_behaviour(Behaviour.DEAD)
    game_state = ArcadeMode(FakeGameEngine())
    game_state.speed = 2.0

    ghost.update_movement(
        actual_map, PhysicsEngine(), 0.025, game_state
    )

    distance = (
        (ghost.collider.world_position.x - 15.0) ** 2
        + (ghost.collider.world_position.y - 25.0) ** 2
    ) ** 0.5
    assert distance == pytest.approx(
        RETURNING_GHOST_SPEED_CELLS_PER_SECOND
        * actual_map.cell_size[0]
        * 2
        * 0.025
    )


def test_dead_ghost_waits_then_chases_after_three_seconds() -> None:
    actual_map = make_map([[True, True]])
    ghost = MovementGhost()
    ghost._origin = (1, 0)
    ghost.collider.position = Vector2(25.0, 25.0)
    ghost.change_behaviour(Behaviour.DEAD)
    game_state = ArcadeMode(FakeGameEngine())

    ghost.update_movement(actual_map, PhysicsEngine(), 0.1, game_state)
    home_position = ghost.collider.world_position
    ghost.update_movement(actual_map, PhysicsEngine(), 2.0, game_state)
    assert ghost.behaviour is Behaviour.DEAD
    assert ghost.collider.world_position == home_position

    ghost.update_movement(actual_map, PhysicsEngine(), 1.0, game_state)

    assert ghost.behaviour is Behaviour.CHASE
    assert ghost.collider.world_position == home_position


def test_dead_ghost_uses_current_super_state_when_respawning() -> None:
    actual_map = make_map([[True, True]])
    ghost = MovementGhost()
    ghost._origin = (1, 0)
    ghost.collider.position = Vector2(25.0, 25.0)
    ghost.change_behaviour(Behaviour.DEAD)
    game_state = ArcadeMode(FakeGameEngine())

    ghost.update_movement(actual_map, PhysicsEngine(), 0.1, game_state)
    game_state.state = PacManState.SUPER
    ghost.update_movement(actual_map, PhysicsEngine(), 3.0, game_state)

    assert ghost.behaviour is Behaviour.FLEAT
