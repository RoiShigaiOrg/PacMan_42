
from typing import Any
from types import SimpleNamespace

from Engine.Graphics.MlxDisplay import MlxDisplay
from Engine.InputHandler.KeyCode import KEY_ENTER, KEY_ESC
from Game.Scenes.EndLevelScene import EndLevel
from Game.GameState.GameStateFactory import GameStateFactory
from game_engine_stub import FakeGameEngine


class FakeMlx:
    def __init__(self, width: int, height: int) -> None:
        self.width = width
        self.data = memoryview(bytearray(width * height * 4))
        self.events: list[tuple[Any, ...]] = []

    def mlx_get_data_addr(
            self, image_ptr: Any) -> tuple[memoryview, int, int, int]:
        return self.data, 32, self.width * 4, 0

    def mlx_put_image_to_window(
            self,
            mlx_ptr: Any,
            window: Any,
            image: Any,
            x: int,
            y: int,
    ) -> None:
        self.events.append(("image", mlx_ptr, window, image, x, y))

    def mlx_clear_window(self, mlx_ptr: Any, window: Any) -> None:
        self.events.append(("clear", mlx_ptr, window))

    def mlx_string_put(
            self,
            mlx_ptr: Any,
            window: Any,
            x: int,
            y: int,
            color: int,
            text: str,
    ) -> None:
        self.events.append(("text", mlx_ptr, window, x, y, color, text))


class FakeSceneManager:
    def __init__(self) -> None:
        self.changes: list[str] = []
        self.screens: dict[str, Any] = {}

    def change_scene(self, scene_id: str) -> None:
        self.changes.append(scene_id)


class FakeEngine:
    def __init__(self, level_time: int = 120) -> None:
        self.scene_manager = FakeSceneManager()
        self.config = {"level_time": level_time}

    def get_config_key(self, key: str) -> Any:
        return self.config[key]


class FakeInputHandler:
    def __init__(self, pressed: set[int] | None = None) -> None:
        self.pressed = pressed or set()

    def was_key_pressed(self, key: int) -> bool:
        return key in self.pressed


def make_scene(
        game: GameStateFactory,
        level_time: int = 120,
) -> tuple[EndLevel, FakeEngine, FakeMlx]:
    engine = FakeEngine(level_time)
    session = FakeMlx(400, 300)
    display = MlxDisplay(session, "image", "mlx", "window", (400, 300))
    return EndLevel(engine, display, game), engine, session


def displayed_text(session: FakeMlx) -> list[str]:
    return [
        str(event[6]) for event in session.events if event[0] == "text"
    ]


def test_end_level_applies_time_and_life_bonus_once() -> None:
    game = GameStateFactory(FakeGameEngine(lives=2))
    stats = game.state
    stats.scores = 500
    stats.level_time = 90.5
    scene, _, _ = make_scene(game)

    scene.render_on_change()

    assert stats.scores == 500 + (90 * 10) + (2 * 200)
    stats.scores += 50
    scene.render_on_change()
    assert stats.scores == 500 + (90 * 10) + (2 * 200) + 50


def test_end_level_bonus_crossing_milestone_awards_and_shows_extra_life(
) -> None:
    game = GameStateFactory(FakeGameEngine(lives=3))
    stats = game.state
    stats.scores = 9900
    stats.level_time = 0.0
    scene, _, session = make_scene(game)

    scene.render_on_change()

    assert stats.scores == 10500
    assert stats.lives == 4

    scene.update(0.1, FakeInputHandler())
    scene.render()

    assert any(
        "Milestone reward  +1 life" in text
        for text in displayed_text(session)
    )


def test_end_level_bonus_crossing_milestone_awards_and_shows_extra_score(
) -> None:
    game = GameStateFactory(FakeGameEngine(lives=4))
    stats = game.state
    stats.scores = 9900
    stats.level_time = 0.0
    scene, _, session = make_scene(game)

    scene.render_on_change()

    # Four remaining lives yield 800 level-bonus points, crossing 10,000;
    # the already-full life count converts that milestone to 2,000 points.
    assert stats.scores == 12700
    assert stats.lives == 4

    scene.update(0.1, FakeInputHandler())
    scene.render()

    assert any(
        "Milestone reward  +2000 points" in text
        for text in displayed_text(session)
    )

    scene.update(1.5, FakeInputHandler())
    scene.update(2.0, FakeInputHandler())
    scene.render()
    assert any("Score  12700" in text for text in displayed_text(session))

    scene.render_on_change()
    assert stats.scores == 12700


def test_end_level_animates_time_then_lives_then_final_score() -> None:
    game = GameStateFactory(FakeGameEngine(lives=2))
    stats = game.state
    stats.scores = 500
    stats.level_time = 90.5
    stats.level_play_time = 30.0
    scene, _, session = make_scene(game)
    scene.render_on_change()

    scene.render()
    texts = displayed_text(session)
    assert any("Time  00:00:30 / 00:02:00  +0" in text for text in texts)
    assert not any("Lives" in text or "Score" in text for text in texts)

    scene.update(8.0, FakeInputHandler())
    scene.render()
    texts = displayed_text(session)
    assert any("+900" in text for text in texts)
    assert any("Lives  2  +0" in text for text in texts)
    assert not any("Score" in text for text in texts)

    scene.update(0.7, FakeInputHandler())
    scene.render()
    texts = displayed_text(session)
    assert any("Lives  2  +400" in text for text in texts)
    assert any("Score  500" in text for text in texts)

    scene.update(1.0, FakeInputHandler())
    scene.render()
    assert any("Score  1800" in text for text in displayed_text(session))
    assert stats.scores == 1800


def test_escaping_end_level_keeps_the_bonus_already_awarded() -> None:
    game = GameStateFactory(FakeGameEngine(lives=1))
    stats = game.state
    stats.scores = 300
    stats.level_time = 100.0
    scene, engine, _ = make_scene(game)
    scene.render_on_change()

    scene.update(0.0, FakeInputHandler({KEY_ESC}))

    assert engine.scene_manager.changes == ["main_scene"]
    assert stats.scores == 300 + (100 * 10) + 200


def test_next_level_auto_win_awards_time_bonus_after_skipping_animation(
) -> None:
    game = GameStateFactory(FakeGameEngine(lives=1))
    stats = game.state
    stats.level_time = 0.0
    scene, engine, session = make_scene(game)

    scene.render_on_change()
    score_after_first_level = stats.scores
    reset_calls: list[bool] = []
    engine.scene_manager.screens["game_scene"] = SimpleNamespace(
        reset_map=lambda: reset_calls.append(True)
    )
    scene.update(0.0, FakeInputHandler({KEY_ENTER}))

    assert stats.level == 2
    assert stats.level_time == 120.0
    assert reset_calls == [True]
    assert engine.scene_manager.changes == ["game_scene"]

    # Simulate an auto-win on the next level, before its timer has ticked.
    scene.render_on_change()
    assert stats.scores == score_after_first_level + 1200 + 200

    scene.render()
    assert any(
        "Time  00:00:00 / 00:02:00  +0" in text
        for text in displayed_text(session)
    )

    scene.update(20.0, FakeInputHandler())
    scene.render()
    assert any("+1200" in text for text in displayed_text(session))
