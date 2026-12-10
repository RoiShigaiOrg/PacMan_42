from Engine.InputHandler.KeyCode import (
    KEY_ESC,
)
from Game.GameState.GameStateFactory import GameStateFactory
from Game.Scenes.CheatScene import CheatScene
from game_engine_stub import FakeGameEngine


class FakeSceneManager:
    def __init__(self) -> None:
        self.changes: list[str] = []

    def change_scene(self, scene_id: str) -> None:
        self.changes.append(scene_id)


class FakeEngine(FakeGameEngine):
    def __init__(self) -> None:
        super().__init__(
            UP=ord("w"),
            DOWN=ord("s"),
            LEFT=ord("a"),
            RIGHT=ord("d"),
        )
        self.scene_manager = FakeSceneManager()


class FakeInput:
    def __init__(self, pressed: set[int]) -> None:
        self.pressed = pressed

    def was_key_pressed(self, key: int) -> bool:
        return key in self.pressed


DOWN_KEY = ord("s")
LEFT_KEY = ord("a")
RIGHT_KEY = ord("d")


def test_cheats_change_only_the_active_game_state() -> None:
    engine = FakeEngine()
    game = GameStateFactory(engine)
    scene = CheatScene(engine, None, game)  # type: ignore[arg-type]
    original_config = dict(engine.config)

    scene.update(0.0, FakeInput({RIGHT_KEY}))
    scene.update(0.0, FakeInput({DOWN_KEY}))
    scene.update(0.0, FakeInput({RIGHT_KEY}))
    scene.update(0.0, FakeInput({DOWN_KEY}))
    scene.update(0.0, FakeInput({RIGHT_KEY}))

    assert (game.state.lives, game.state.scores, game.state.speed) == (
        4,
        1000,
        1.1,
    )
    assert game.state.cheated()
    assert engine.config == original_config


def test_cheat_scene_returns_to_the_existing_game_scene() -> None:
    engine = FakeEngine()
    scene = CheatScene(
        engine,
        None,  # type: ignore[arg-type]
        GameStateFactory(engine),
    )

    scene.update(0.0, FakeInput({KEY_ESC}))

    assert engine.scene_manager.changes == ["game_scene"]


def test_cheat_scene_uses_configured_down_key_for_selection() -> None:
    engine = FakeEngine()
    game = GameStateFactory(engine)
    scene = CheatScene(engine, None, game)  # type: ignore[arg-type]

    scene.update(0.0, FakeInput({DOWN_KEY}))
    scene.update(0.0, FakeInput({RIGHT_KEY}))

    assert game.state.scores == 1000


def test_cheat_scene_toggles_invulnerability() -> None:
    engine = FakeEngine()
    game = GameStateFactory(engine)
    scene = CheatScene(engine, None, game)  # type: ignore[arg-type]

    for _ in range(3):
        scene.update(0.0, FakeInput({DOWN_KEY}))
    scene.update(0.0, FakeInput({RIGHT_KEY}))

    assert game.state.invulnerable
    assert game.state.cheated()

    scene.update(0.0, FakeInput({LEFT_KEY}))

    assert not game.state.invulnerable


def test_cheat_scene_caps_lives_at_four() -> None:
    engine = FakeEngine()
    game = GameStateFactory(engine)
    scene = CheatScene(engine, None, game)  # type: ignore[arg-type]

    for _ in range(5):
        scene.update(0.0, FakeInput({RIGHT_KEY}))

    assert game.state.lives == 4
