from Engine.InputHandler import InputHandler
from Engine.Engine import Engine
from Engine.InputHandler.KeyCode import KEY_ESC
from Engine.Graphics import MlxDisplay, Rect
from .Component import Component
from typing import List, Tuple, Callable


class Pannel(Component):
    """ Pannel Class Definition

    The Pannel Component is a UI Object that can contain multiple
        other Component Object. It act as a tiny display and listen
        to the user inputs to iterate and interact with the contained
        Component Object.
    """

    def __init__(
            self,
            engine: Engine,
            width: float,
            height: float,
            components: List[Component],
            callback: Callable[[], None] | None = None) -> None:
        """Init Method of the Pannel Object.

        Args:
            engine (Engine): Engine providing the required services.
            width (float): Width in pixels.
            height (float): Height in pixels.
            components (List[Component]): Components displayed in the panel.
            callback (Callable[[], None] | None): Callback to invoke.

        Returns:
            None: This method does not return a value.
        """
        if not components or not isinstance(components, List):
            raise ValueError("Pannel: Invalid Iterable Type")
        if width <= 0.0 or height <= 0.0:
            raise ValueError("Pannel: Invalid Dimension")
        self.__engine: Engine = engine
        self._dimension: Tuple[float, float] = (width, height)
        self.components: List[Component] = components
        self.__callback: Callable[[], None] | None = callback
        self.__shape: Rect | None = None
        self._label: str | None = None
        self.__selector: int = 0

    def update(self, input_handler: InputHandler) -> None:
        """Update Method of the Pannel Object.

        Args:
            input_handler (InputHandler): Input handler to read input from.

        Returns:
            None: This method does not return a value.
        """
        key_pressed: int | None = input_handler.last_key_pressed
        if key_pressed == self.__engine.get_config_key("UP"):
            self.__process_up()
            return
        if key_pressed == self.__engine.get_config_key("DOWN"):
            self.__process_down()
            return
        if key_pressed == KEY_ESC:
            self.callback()
            return
        if key_pressed:
            self.components[self.__selector].update(input_handler)

    def render(
            self,
            display: MlxDisplay,
            pos: Tuple[int, int]) -> None:
        """Render method of the Pannel Object.

        Args:
            display (MlxDisplay): Display to draw on.
            pos (Tuple[int, int]): Position to use.

        Returns:
            None: This method does not return a value.
        """
        width = max(1, display.relative_width(self._dimension[0]))
        height = max(1, display.relative_height(self._dimension[1]))
        if not self.__shape:
            self.__shape = Rect(
                    width,
                    height,
                    pos[0], pos[1],
                    0xFF0000FF,
                )
        self.__shape.update_size(width, height)
        self.__shape.update_pos(pos[0], pos[1])
        self.__shape.draw(display)
        component_y = pos[1]
        for component in self.components:
            component.render(display, (pos[0], component_y))
            component_y += max(1, display.relative_height(component.size[1]))

    def render_label(self, display: MlxDisplay, pos: Tuple[int, int]) -> None:
        """Draw the attached, centered label after the panel is presented.

        Args:
            display (MlxDisplay): Display to draw on.
            pos (Tuple[int, int]): Position to use.

        Returns:
            None: This method does not return a value.
        """
        if self.__shape is not None:
            self.__shape.draw_text(display)
        component_y = pos[1]
        for component in self.components:
            component.render_label(display, (pos[0], component_y))
            component_y += max(1, display.relative_height(component.size[1]))

    def callback(self) -> None:
        """Run the callback for the selected component.

        Returns:
            None: This method does not return a value.
        """
        if not self.__callback:
            raise ValueError("Pannel: No callback method associated")
        self.__callback()

    def reset_selection(self) -> None:
        """Select the first component, for example when starting a new game.

        Returns:
            None: This method does not return a value.
        """
        self.components[self.__selector].unselect()
        self.__selector = 0
        self.components[self.__selector].select()

    def __process_up(self) -> None:
        """Process Up method to select the previous Component."""
        self.components[self.__selector].unselect()
        self.__selector = self.__selector - 1
        if self.__selector < 0:
            self.__selector = len(self.components) - 1
        self.components[self.__selector].select()

    def __process_down(self) -> None:
        """Process Down method to select the next Component."""
        self.components[self.__selector].unselect()
        self.__selector = (self.__selector + 1) % len(
                self.components
            )
        if self.__selector < 0:
            self.__selector = len(self.components) - 1
        self.components[self.__selector].select()
