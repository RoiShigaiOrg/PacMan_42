from .Components import Components
from typing import Any


class TextBox(Components):
    """
        TextBox Class definition

        TextBox is a Component type object mainly used to display text.
    """

    CHARACTER_WIDTH: int = 8
    CHARACTER_HEIGHT: int = 16

    def __init__(self, text: str, color: int) -> None:
        """Init Method of the TextBox component.

        Args:
            text (str): Text to process or display.
            color (int): Color to apply.

        Returns:
            None: This method does not return a value.
        """
        self.__text = text
        if not 0 <= color <= 0xFFFFFFFF:
            raise ValueError("TextBox: Not valid color value")
        self.__color = color

    @property
    def text_size(self) -> tuple[int, int]:
        """Return the fixed-size dimensions used by the MLX text font.

        Returns:
            tuple[int, int]: the fixed-size dimensions used by the MLX text
                font.
        """
        return len(self.__text) * self.CHARACTER_WIDTH, self.CHARACTER_HEIGHT

    def draw(self, display: Any, pos_x: int, pos_y: int) -> None:
        """Draw method for TextBox.

        Args:
            display (Any): Display to draw on.
            pos_x (int): Horizontal position.
            pos_y (int): Vertical position.

        Returns:
            None: This method does not return a value.
        """
        display.write_text(pos_x, pos_y, self.__color, self.__text)

    def update_color(self, color: int) -> None:
        """Update color value of the TextBox Components.

        Args:
            color (int): Color to apply.

        Returns:
            None: This method does not return a value.
        """
        if not 0 <= color <= 0xFFFFFFFF:
            raise ValueError("TextBox: Not valid color value")
        self.__color = color

    def update_text(self, text: str) -> None:
        """Update the text value of the TextBox Component.

        Args:
            text (str): Text to process or display.

        Returns:
            None: This method does not return a value.
        """
        self.__text = text
