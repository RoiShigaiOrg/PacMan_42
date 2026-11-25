from Engine.Graphics import MlxDisplay
from Engine.InputHandler import InputHandler
from Game.UI.Clickable import Clickable
from Game.UI.Component import Component
from Game.UI.InputBar import InputBar
from Game.UI.Pannel import Pannel
from Game.UI.Selector import Selector
from Game.UI.TextPannel import TextPannel


class FakeDisplay:
    width = 100
    height = 100

    def relative_width(self, value: float) -> int:
        return int(self.width * value)

    def relative_height(self, value: float) -> int:
        return int(self.height * value)

    def draw_pixel(self, _x: int, _y: int, _color: int) -> None:
        pass


class FakeEngine:
    def get_config_key(self, _key: str) -> int:
        return 0


class RecordingComponent(Component):
    def __init__(
            self,
            width: float,
            height: float,
            rendered_positions: list[tuple[int, int]],
            label_positions: list[tuple[int, int]],
    ) -> None:
        self._dimension = (width, height)
        self.rendered_positions = rendered_positions
        self.label_positions = label_positions

    def update(self, _input_handler: InputHandler) -> None:
        pass

    def render(
            self,
            _display: MlxDisplay,
            pos: tuple[int, int],
    ) -> None:
        self.rendered_positions.append(pos)

    def render_label(
            self,
            _display: MlxDisplay,
            pos: tuple[int, int],
    ) -> None:
        self.label_positions.append(pos)

    def callback(self) -> None:
        pass


def test_all_ui_components_expose_their_relative_size() -> None:
    components: list[Component] = [
        Clickable(0.2, 0.1),
        InputBar(0.2, 0.1),
        Pannel(FakeEngine(), 0.2, 0.1, [Clickable(0.1, 0.05)]),
        Selector(FakeEngine(), 0.2, 0.1, ["a", "b"], first_key="a"),
        TextPannel(0.2, 0.1, (0xFF000000, 0xFF0A0A0A)),
    ]

    assert [component.size for component in components] == [(0.2, 0.1)] * 5


def test_pannel_stacks_components_and_labels_by_component_height() -> None:
    display = FakeDisplay()
    rendered_positions: list[tuple[int, int]] = []
    label_positions: list[tuple[int, int]] = []
    components = [
        RecordingComponent(0.2, 0.1, rendered_positions, label_positions),
        RecordingComponent(0.2, 0.2, rendered_positions, label_positions),
        RecordingComponent(0.2, 0.05, rendered_positions, label_positions),
    ]
    pannel = Pannel(FakeEngine(), 0.5, 0.5, components)

    pannel.render(display, (7, 11))
    pannel.render_label(display, (7, 11))

    expected_positions = [(7, 11), (7, 21), (7, 41)]
    assert rendered_positions == expected_positions
    assert label_positions == expected_positions
