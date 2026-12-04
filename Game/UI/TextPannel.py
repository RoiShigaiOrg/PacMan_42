from Engine.InputHandler import InputHandler
from Engine.InputHandler.KeyCode import KEY_ENTER
from .Component import Component
from Engine.Graphics import MlxDisplay, Rect, TEXT_CENTER, TextBox
from typing import Callable, Tuple


class TextPannel(Component):
    """ TextPannel Class Definition

    Text Pannel is a simple UI Component mean to simply
        display text and work with the Component API features
        as holding selection easily react to any event easily.
    """

    def __init__(
            self,
            width: float, height: float,
            color: Tuple[int, int],
            callback: Callable[[], None] | None = None) -> None:
        """Init Method of the TextPannel Object.

        Args:
            width (float): Width in pixels.
            height (float): Height in pixels.
            color (Tuple[int, int]): Color to apply.
            callback (Callable[[], None] | None): Callback to invoke.

        Returns:
            None: This method does not return a value.
        """
        if width <= 0.0 or height <= 0.0:
            raise ValueError("TextPannel: Invalid dimension")
        self._dimension: Tuple[float, float] = (width, height)
        self._color: Tuple[int, int] = color
        if callback:
            self.__callback = callback
        self.__shape: Rect | None = None
        self.__text_box: TextBox | None = None
        self._label: str | None = None
        self._selected: bool = False

    def add_label(self, text: str) -> None:
        """Set the label and attach it to the panel for centered drawing.

        Args:
            text (str): Text to process or display.

        Returns:
            None: This method does not return a value.
        """
        self._label = text
        self.__text_box = TextBox(text, 0xFFFFFFFF)
        if self.__shape is not None:
            self.__shape.add_text(self.__text_box, TEXT_CENTER)

    def update(self, input_handler: InputHandler) -> None:
        """Update Method of the TextPannel.

        Args:
            input_handler (InputHandler): Input handler to read input from.

        Returns:
            None: This method does not return a value.
        """
        if input_handler.was_key_pressed(KEY_ENTER):
            self.callback()

    def callback(self) -> None:
        """Run this panel's action.

        Returns:
            None: This method does not return a value.
        """
        if self.__callback is None:
            raise ValueError("TextPannel: No Callback function associated")
        self.__callback()

    def render(
            self,
            display: MlxDisplay,
            pos: Tuple[int, int]) -> None:
        """Render Method of the TextPannel Object.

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
                    self._color[0],
                )
            if self.__text_box is not None:
                self.__shape.add_text(self.__text_box, TEXT_CENTER)
        else:
            self.__shape.update_size(width, height)
            self.__shape.update_pos(pos[0], pos[1])
        color: int = self._color[1] if self._selected else self._color[0]
        self.__shape.update_color(color)
        self.__shape.fill(display)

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
