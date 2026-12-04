from Engine.InputHandler.InputHandler import InputHandler
from Engine.Graphics.Components.Rect import Rect
from Engine.Graphics.Components.TextBox import TextBox
from typing import Any


class Button:
    """A rectangular UI control that reacts to the left mouse button."""

    def __init__(
            self,
            width: int,
            height: int,
            color_1: int,
            color_2: int,
            text: str | None = None) -> None:
        """Init Method of the Button Widget.

        Args:
            width (int): Width in pixels.
            height (int): Height in pixels.
            color_1 (int): Primary button color.
            color_2 (int): Alternate button color.
            text (str | None): Text to process or display.

        Returns:
            None: This method does not return a value.
        """
        if width <= 0 or height <= 0:
            raise ValueError("button dimensions must be positive")
        self.x: int = 0
        self.y: int = 0
        self.width = width
        self.height = height
        self.rect = Rect(width, height, self.x, self.y, color_1)
        if text:
            self.rect.add_text(TextBox(text, color_2))
        self.hovered = False
        self.color = [color_1, color_2]

    def contains(self, position: tuple[int, int]) -> bool:
        """Return whether a window-coordinate position is inside the button.

        Args:
            position (tuple[int, int]): Position to use.

        Returns:
            bool: Whether the requested item is contained.
        """
        mouse_x, mouse_y = position
        return (
            self.x <= mouse_x < self.x + self.width
            and self.y <= mouse_y < self.y + self.height
        )

    def draw(self, display: Any) -> None:
        """Draw the button on the display.

        Args:
            display (Any): Display to draw on.

        Returns:
            None: This method does not return a value.
        """
        color = self.color[1] if self.hovered else self.color[0]
        self.rect.update_color(color)
        self.rect.draw(display)

    def update(self, input_handler: InputHandler) -> bool:
        """Update hover state and return whether the button was clicked.

        Args:
            input_handler (InputHandler): Input handler to read input from.

        Returns:
            bool: Whether the operation succeeded.
        """
        self.hovered = self.contains(input_handler.mouse_position)
        return self.hovered and bool(
            input_handler.was_mouse_button_pressed(1)
        )
