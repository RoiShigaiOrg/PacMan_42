from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from Engine.InputHandler.KeyCode import KEY_D, KEY_Q, KEY_S, KEY_Z
from Engine.Physics import PhysicsEngine
from Engine.SceneManager.Scene.Scene import Scene
from Engine.Sprite import Sprite, SpriteFrame
from Game.Ghosts.Ghost import Behaviour
from Game.MapGeneration.Cell import Cell
from Game.MapGeneration.MapGeneration import Map
from Game.Player.Player import Player
from Game.Scenes.MapScene import MapScene
from Game.GameState import PacManState


class FakeDisplay:
    pass


class FakeSpriteSheet:
    def __init__(self) -> None:
        colors = {
            "walk_right": 0xFFFF0000,
            "walk_left": 0xFF00FF00,
            "walk_up": 0xFF0000FF,
            "walk_down": 0xFFFFFF00,
            "dead": 0xFFFF00FF,
        }
        self._frames = {
            tag: (
                SpriteFrame(Sprite((1, 1), [[color]]), 100),
                SpriteFrame(Sprite((1, 1), [[color ^ 0x00000001]]), 100),
            )
            for tag, color in colors.items()
        }

    def get_sprite(self, tag: str) -> tuple[SpriteFrame, ...]:
        return self._frames[tag]


class FakeEngine:
    def __init__(self) -> None:
        self.sprite_sheet = FakeSpriteSheet()
        self.config = {
            "UP": KEY_Z,
            "DOWN": KEY_S,
            "LEFT": KEY_Q,
            "RIGHT": KEY_D,
        }

    def load_sprite_sheet(
            self, _image_path: Path, _metadata_path: Path,
    ) -> FakeSpriteSheet:
        return self.sprite_sheet

    def get_config_key(self, key: str) -> int:
        return self.config[key]


class PixelDisplay:
    def __init__(self) -> None:
        self.pixels: set[tuple[int, int]] = set()

    def draw_pixel(self, x: int, y: int, _color: int) -> None:
        self.pixels.add((x, y))


class FakeInput:
    def __init__(self, pressed: set[int] | None = None) -> None:
        self.pressed = pressed or set()

    def was_key_pressed(self, key: int) -> bool:
        return key in self.pressed

    def is_key_down(self, _key: int) -> bool:
        return False


def make_map(blocked: set[tuple[int, int]] | None = None) -> Map:
    blocked = blocked or set()
    actual_map = Map.__new__(Map)
    actual_map.width = 5
    actual_map.height = 5
    actual_map.grid = [
        [
            Cell((column, row), (column, row) not in blocked)
            for column in range(actual_map.width)
        ]
        for row in range(actual_map.height)
    ]
    actual_map._Map__pellet = []
    actual_map.set_colliders(10, 10, 50, 50)
    return actual_map


def make_player(
        blocked: set[tuple[int, int]] | None = None,
) -> tuple[Player, Map]:
    player = Player(
        FakeEngine(),
        movement_speed=12.0,
    )
    actual_map = make_map(blocked)
    player.InitPlayer(FakeDisplay(), actual_map)
    return player, actual_map


def test_player_starts_with_right_animation_when_stationary() -> None:
    player, _actual_map = make_player()

    assert player.direction.length_squared() == 0
    assert player.visual_state == ("right", 0)


def test_player_switches_animation_when_actual_direction_changes() -> None:
    key_to_animation = (
        (KEY_D, "right"),
        (KEY_Q, "left"),
        (KEY_Z, "up"),
        (KEY_S, "down"),
    )

    for key, expected_animation in key_to_animation:
        player, actual_map = make_player()
        player.update_direction(
            FakeInput({key}), actual_map, PhysicsEngine(), 0.01
        )
        assert player.visual_state == (expected_animation, 0)


def test_player_keeps_animation_until_buffered_turn_is_reached() -> None:
    player, actual_map = make_player()
    physics = PhysicsEngine()

    player.update_direction(
        FakeInput({KEY_D}), actual_map, physics, 0.025
    )
    player.update_direction(
        FakeInput({KEY_Z}), actual_map, physics, 0.025
    )
    visual_state = player.visual_state
    assert visual_state is not None and visual_state[0] == "right"

    player.update_direction(FakeInput(), actual_map, physics, 0.1)

    assert player.direction.y < 0
    visual_state = player.visual_state
    assert visual_state is not None and visual_state[0] == "up"


def test_blocked_direction_falls_back_to_right_animation() -> None:
    # The Player starts in cell (2, 2), so (1, 2) blocks a left turn.
    player, actual_map = make_player({(1, 2)})

    player.update_direction(
        FakeInput({KEY_Q}), actual_map, PhysicsEngine(), 0.01
    )

    assert player.direction.length_squared() == 0
    assert player.visual_state == ("right", 0)


def test_player_sprite_is_scaled_to_square_cell_display_pixels() -> None:
    player, _actual_map = make_player()
    display = PixelDisplay()

    player.draw(display)

    assert len(display.pixels) == 100
    assert min(x for x, _y in display.pixels) == 30
    assert max(x for x, _y in display.pixels) == 39
    assert min(y for _x, y in display.pixels) == 30
    assert max(y for _x, y in display.pixels) == 39


def test_hidden_player_does_not_draw_its_sprite() -> None:
    player, _actual_map = make_player()
    display = PixelDisplay()
    player.blink_visible = False

    player.draw(display)

    assert display.pixels == set()


def test_blink_visibility_tracks_player_state_and_ghost_home_wait() -> None:
    scene = MapScene.__new__(MapScene)
    Scene.__init__(scene)
    scene._MapScene__blink_elapsed = 0.0
    scene.game = SimpleNamespace(state=SimpleNamespace(
        state=PacManState.DEAD,
        power_remaining=0.0,
    ))
    player = SimpleNamespace(
        blink_visible=True, position=(10, 10), size=(10, 10)
    )
    travelling_ghost = SimpleNamespace(
        blink_visible=True,
        is_waiting_to_respawn=False,
        position=(30, 10),
        size=(10, 10),
    )
    scene._MapScene__player = player
    scene._MapScene__ghosts = {"ghost": travelling_ghost}

    scene._MapScene__update_blinking(0.2)

    assert player.blink_visible is False
    assert travelling_ghost.blink_visible is True
    assert scene.dirty_regions == ((10, 10, 10, 10),)

    travelling_ghost.is_waiting_to_respawn = True
    scene._MapScene__update_blinking(0.01)

    assert travelling_ghost.blink_visible is False
    assert scene.dirty_regions == (
        (10, 10, 10, 10), (30, 10, 10, 10)
    )

    scene.game.state.state = PacManState.SUPER
    scene.game.state.power_remaining = 1.5
    scene._MapScene__update_blinking(0.2)
    assert player.blink_visible is True

    scene._MapScene__update_blinking(0.2)
    assert player.blink_visible is False

    scene.game.state.power_remaining = 5.0
    scene._MapScene__update_blinking(0.01)
    assert player.blink_visible is True


def test_reset_map_resets_ghost_state_and_blink_phase(
        monkeypatch: pytest.MonkeyPatch,
) -> None:
    class ResetMap:
        def __init__(self, _engine: Any, _seed: int) -> None:
            self.graph = object()

        def draw(self, _display: Any) -> None:
            pass

        def graph_territories(
                self, _origins: dict[str, tuple[int, int]], _radius: int
        ) -> dict[str, tuple[tuple[int, int], ...]]:
            return {
                name: (origin,) for name, origin in _origins.items()
            }

        def cell_coordinates_at(self, _position: Any) -> tuple[int, int]:
            return (0, 0)

    class ResetPlayer:
        def __init__(self, _engine: Any) -> None:
            pass

        def InitPlayer(
                self, _display: Any, _map: Any
        ) -> None:
            pass

    class ResetGhost:
        def __init__(self) -> None:
            self.behaviour = Behaviour.DEAD
            self.waiting_to_respawn = True
            self.blink_visible = False
            self.origin = (0, 0)
            self.collider = SimpleNamespace(world_position=(0, 0))

        def init_ghost(self, _display: Any, _map: Any) -> None:
            pass

        def change_behaviour(self, behaviour: Behaviour) -> None:
            self.behaviour = behaviour
            self.waiting_to_respawn = False

        def set_roam_territory(
                self, _territory: tuple[tuple[int, int], ...]
        ) -> None:
            pass

        def behaviour_context(self, *_args: Any) -> None:
            return None

        def compute_target(self, _context: Any) -> Any:
            return SimpleNamespace(
                target=(0, 0), allowed_cells=None, pathfinding=True
            )

        def compute_path(self, *_args: Any) -> None:
            pass

    class ResetDisplay:
        def clear(self, _color: int) -> None:
            pass

        def snapshot(self) -> bytes:
            return b""

    scene = MapScene.__new__(MapScene)
    Scene.__init__(scene)
    scene._MapScene__blink_elapsed = 0.4
    scene._MapScene__engine = SimpleNamespace(
        get_config_key=lambda _key: False
    )
    scene.game = SimpleNamespace(
        state=SimpleNamespace(level_seed=lambda: 1)
    )
    scene.display = ResetDisplay()
    ghost = ResetGhost()
    scene._MapScene__ghosts = {"ghost": ghost}
    scene._MapScene__ghost_targets = {}

    monkeypatch.setitem(MapScene.reset_map.__globals__, "Map", ResetMap)
    monkeypatch.setitem(MapScene.reset_map.__globals__, "Player", ResetPlayer)
    monkeypatch.setattr(
        MapScene, "_MapScene__configure_map_layout", lambda _self: None
    )
    monkeypatch.setattr(
        MapScene, "_MapScene__consume_player_pellet", lambda _self: None
    )
    monkeypatch.setattr(
        MapScene, "mark_full_screen_dirty", lambda _self, _display: None
    )

    scene.reset_map()

    assert scene._MapScene__blink_elapsed == 0.0
    assert ghost.behaviour is Behaviour.CHASE
    assert not ghost.waiting_to_respawn
    assert ghost.blink_visible


def test_idle_animation_frame_change_invalidates_player_region() -> None:
    player, actual_map = make_player()
    scene = MapScene.__new__(MapScene)
    Scene.__init__(scene)
    scene.map = actual_map
    scene._MapScene__player = player
    scene._MapScene__physics = PhysicsEngine()
    scene.game = SimpleNamespace(state=SimpleNamespace(
        state=PacManState.NORMAL,
        speed=1.0,
        movement_speed=1.0,
    ))

    scene._MapScene__update_player(FakeInput(), 0.1)

    assert player.position == (30, 30)
    assert player.visual_state == ("right", 1)
    assert scene.dirty_regions == ((30, 30, 10, 10),)


def test_game_over_advances_death_animation_and_changes_scene() -> None:
    player, _actual_map = make_player()
    player.set_dead()
    player.blink_visible = False

    class GameOverState:
        running = True
        level_play_time = 0.0

        def time_in_level(self, _delta_time: float) -> None:
            pass

        def update_death_recovery(self, _delta_time: float) -> None:
            pass

        def update_power_remaining(self, _delta_time: float) -> None:
            pass

        def update_ghost_eat_slow(self, _delta_time: float) -> None:
            pass

        def is_over(self) -> bool:
            return True

    scene = MapScene.__new__(MapScene)
    Scene.__init__(scene)
    scene.game = SimpleNamespace(state=GameOverState())
    scene._MapScene__player = player
    scene.play_timer = SimpleNamespace(set_time=lambda _time: None)
    transitions: list[str] = []
    scene._MapScene__engine = SimpleNamespace(
        scene_manager=SimpleNamespace(change_scene=transitions.append)
    )
    scene.reset_map = lambda: None  # type: ignore[method-assign]

    scene.update(0.1, FakeInput())

    assert player.visual_state == ("dead", 1)
    assert player.blink_visible is True
    assert scene.dirty_regions == ((30, 30, 10, 10),)
    assert transitions == []

    scene.update(0.1, FakeInput())

    assert transitions == ["game_over_scene"]
