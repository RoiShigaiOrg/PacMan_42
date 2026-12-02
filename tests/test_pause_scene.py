from types import SimpleNamespace
from typing import Any

from Engine.InputHandler.KeyCode import KEY_ESC
from Engine.SceneManager.Scene.Scene import Scene
from Game.GameState.GameStateFactory import GameStateFactory
from Game.Scenes.MapScene import MapScene
from Game.UI.Pannel import Pannel
from Game.UI.TextPannel import TextPannel
from game_engine_stub import FakeGameEngine


class FakeDisplay:
    width = 200
    height = 100

    def __init__(self) -> None:
        self.events: list[str] = []
        self.restored_regions: list[tuple[int, int, int, int]] = []

    def relative_width(self, ratio: float) -> int:
        return int(self.width * ratio)

    def relative_height(self, ratio: float) -> int:
        return int(self.height * ratio)

    def restore_region(
            self,
            _snapshot: bytes,
            _x: int,
            _y: int,
            _width: int,
            _height: int,
    ) -> None:
        self.restored_regions.append((_x, _y, _width, _height))

    def render(self) -> None:
        self.events.append("display")


class FakePauseMenu:
    def __init__(self, events: list[str] | None = None) -> None:
        self.events = events if events is not None else []
        self.update_count = 0
        self.selection_resets = 0

    def render(self, _display: FakeDisplay, _pos: tuple[int, int]) -> None:
        self.events.append("menu")

    def render_label(
            self, _display: FakeDisplay, _pos: tuple[int, int]
    ) -> None:
        self.events.append("labels")

    def update(self, _input_handler: object) -> None:
        self.update_count += 1

    def reset_selection(self) -> None:
        self.selection_resets += 1


def add_fake_hud(scene: MapScene) -> None:
    """ HUD elements drawn by render() in every state, even when paused """
    scene.play_timer = SimpleNamespace(draw=lambda _display: None)
    scene.level_display = SimpleNamespace(draw=lambda _display: None)
    scene.score = SimpleNamespace(draw=lambda _display: None)


def test_paused_scene_presents_menu_in_the_same_frame() -> None:
    scene = MapScene.__new__(MapScene)
    Scene.__init__(scene)
    display = FakeDisplay()
    menu = FakePauseMenu(display.events)
    scene.game = SimpleNamespace(state=SimpleNamespace(running=False))
    scene.display = display
    scene.map = SimpleNamespace(
        render_pellets=lambda _display, _regions: None
    )
    scene._MapScene__pause_menu = menu
    scene._MapScene__static_layer = b""
    add_fake_hud(scene)

    scene.render()

    assert display.events == ["menu", "display", "labels"]


def test_paused_scene_redraws_pellets_in_invalidated_regions() -> None:
    scene = MapScene.__new__(MapScene)
    Scene.__init__(scene)
    display = FakeDisplay()
    menu = FakePauseMenu(display.events)
    pellet_redraws: list[tuple[tuple[int, int, int, int], ...]] = []
    scene.game = SimpleNamespace(state=SimpleNamespace(running=False))
    scene.display = display
    scene.map = SimpleNamespace(render_pellets=lambda _display, regions: (
        pellet_redraws.append(regions)
    ))
    scene._MapScene__pause_menu = menu
    scene._MapScene__static_layer = b""
    add_fake_hud(scene)
    scene.mark_full_screen_dirty(display)

    scene.render()

    assert pellet_redraws == [((0, 0, 200, 100),)]


def test_paused_scene_updates_only_the_pause_menu() -> None:
    scene = MapScene.__new__(MapScene)
    Scene.__init__(scene)
    menu = FakePauseMenu()

    class PausedState:
        running = False

        def time_in_level(self, _delta_time: float) -> None:
            raise AssertionError("game time advanced while paused")

    scene.game = SimpleNamespace(state=PausedState())
    scene._MapScene__pause_menu = menu

    scene.update(1.0, object())

    assert menu.update_count == 1


def test_resuming_invalidates_the_pause_panel_region() -> None:
    scene = MapScene.__new__(MapScene)
    Scene.__init__(scene)
    display = FakeDisplay()
    scene.display = display
    scene.game = SimpleNamespace(state=SimpleNamespace(running=False))

    scene._MapScene__toggle_pause()

    assert scene.game.state.running is True
    assert scene.dirty_regions == ((80, 30, 40, 30),)
    scene.restore_dirty_regions(display, b"")
    assert display.restored_regions == [(80, 30, 40, 30)]


def test_escape_resumes_from_the_pause_menu() -> None:
    resumed: list[bool] = []
    menu = Pannel(
        SimpleNamespace(get_config_key=lambda _key: 0),
        0.2,
        0.3,
        [TextPannel(0.2, 0.1, (0xFF000000, 0xFF0A0A0A))],
        lambda: resumed.append(True),
    )  # type: ignore[arg-type]

    menu.update(
        SimpleNamespace(last_key_pressed=KEY_ESC)  # type: ignore[arg-type]
    )

    assert resumed == [True]


def test_start_new_game_resets_game_state_and_pause_selection(
        monkeypatch: Any,
) -> None:
    scene = MapScene.__new__(MapScene)
    Scene.__init__(scene)
    game = GameStateFactory(FakeGameEngine())
    game.state.running = False
    game.state.scores = 1200
    game.state.lives = 1
    scene.game = game
    menu = FakePauseMenu()
    scene._MapScene__pause_menu = menu
    scene.lives = SimpleNamespace(set_lives=lambda value: setattr(
        scene, "displayed_lives", value
    ))
    scene.score = SimpleNamespace(set_score=lambda value: setattr(
        scene, "displayed_score", value
    ))
    scene.power_timer = SimpleNamespace(set_time=lambda value: setattr(
        scene, "displayed_power", value
    ))
    reset_calls: list[bool] = []
    monkeypatch.setattr(MapScene, "_MapScene__create_ghosts", lambda _self: {})
    monkeypatch.setattr(
        MapScene,
        "reset_map",
        lambda _self: reset_calls.append(True),
    )

    scene.start_new_game()

    assert scene.game.state.running is True
    assert scene.game.state.scores == 0
    assert scene.game.state.lives == 3
    assert menu.selection_resets == 1
    assert reset_calls == [True]
    assert scene.displayed_lives == 3
    assert scene.displayed_score == 0
    assert scene.displayed_power == 0.0
