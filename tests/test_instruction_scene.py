from Engine.InputHandler.KeyCode import KEY_ESC
from Game.Scenes.InstructionScene import InstructionScene


class FakeDisplay:
    width = 800
    height = 600

    def __init__(self) -> None:
        self.clear_window_calls = 0
        self.cleared_colors: list[int] = []
        self.render_calls = 0
        self.text: list[tuple[int, int, int, str]] = []

    def clear_window(self) -> None:
        self.clear_window_calls += 1

    def clear(self, color: int) -> None:
        self.cleared_colors.append(color)

    def render(self) -> None:
        self.render_calls += 1

    def relative_height(self, ratio: float) -> int:
        return int(self.height * ratio)

    def write_text(
            self, x: int, y: int, color: int, text: str
    ) -> None:
        self.text.append((x, y, color, text))


class FakeSceneManager:
    def __init__(self) -> None:
        self.changed_scenes: list[str] = []

    def change_scene(self, scene_id: str) -> None:
        self.changed_scenes.append(scene_id)


class FakeEngine:
    def __init__(self) -> None:
        self.keys = {
            "UP": ord("w"),
            "DOWN": ord("s"),
            "LEFT": ord("a"),
            "RIGHT": ord("d"),
        }
        self.scene_manager = FakeSceneManager()

    def get_config_key(self, key: str) -> int:
        return self.keys[key]


class FakeInput:
    def __init__(self, pressed: set[int]) -> None:
        self.pressed = pressed

    def was_key_pressed(self, key: int) -> bool:
        return key in self.pressed


def test_instruction_scene_renders_one_configured_row_per_frame() -> None:
    engine = FakeEngine()
    display = FakeDisplay()
    scene = InstructionScene(engine, display)  # type: ignore[arg-type]

    scene.render_on_change()

    assert display.clear_window_calls == 1
    assert display.cleared_colors == [0xFF000000]
    assert display.render_calls == 1

    scene.render()
    assert len(display.text) == 1
    assert display.text[0][3] == "UP: W       DOWN: S"

    for _ in range(8):
        scene.render()

    assert len(display.text) == 9
    rendered = [text for _, _, _, text in display.text]
    assert "LEFT: A       RIGHT: D" in rendered
    assert "F1: Open cheats     F2: Reset map" in rendered
    assert "Every 10000 points you gain special bonus !!" in rendered

    scene.render()
    assert len(display.text) == 9


def test_instruction_scene_returns_to_main_menu_on_escape() -> None:
    engine = FakeEngine()
    scene = InstructionScene(engine, FakeDisplay())  # type: ignore[arg-type]

    scene.update(0.0, FakeInput({KEY_ESC}))  # type: ignore[arg-type]

    assert engine.scene_manager.changed_scenes == ["main_scene"]
