from Engine.InputHandler import InputHandler
from Engine.Graphics import MlxDisplay
from abc import ABC, abstractmethod
from typing import Tuple


class Component(ABC):
    """ Component Abstract Class Definition

    A Component is an Abstract Class that serve to create different
        UI experience obect within the Game. Component make sure that
        the abstract method are complete for easier implementation
        within the Program.
    """

    _label: str | None = None
    _selected: bool = False
    _dimension: Tuple[float, float]

    @abstractmethod
    def update(self, input_handler: InputHandler) -> object | None:
        """Update Abstract Method of the Component Object.

        Args:
            input_handler (InputHandler): Input handler to read input from.

        Returns:
            object | None: Result of handling the input, if any.
        """
        ...

    @abstractmethod
    def render(self, display: MlxDisplay, pos: Tuple[int, int]) -> None:
        """Render Abstract Method of the Component Object.

        Args:
            display (MlxDisplay): Display to draw on.
            pos (Tuple[int, int]): Position to use.

        Returns:
            None: This method does not return a value.
        """
        ...

    @abstractmethod
    def callback(self) -> None:
        """Activate the component from the option scene.

        Returns:
            None: This method does not return a value.
        """
        ...

    @property
    def size(self) -> Tuple[float, float]:
        """Return the size ratio of the Component.

        Returns:
            Tuple[float, float]: the size ratio of the Component.
        """
        return self._dimension

    def select(self) -> None:
        """Select Method of the component.

        Returns:
            None: This method does not return a value.
        """
        self._selected = True

    def unselect(self) -> None:
        """Unselect Method of the component.

        Returns:
            None: This method does not return a value.
        """
        self._selected = False

    def add_label(self, text: str) -> None:
        """Add text Label to this Selector.

        Args:
            text (str): Text to process or display.

        Returns:
            None: This method does not return a value.
        """
        self._label: str = text

    def render_label(
            self,
            display: MlxDisplay,
            pos: Tuple[int, int]) -> None:
        """Draw the label after the display image has been presented.

        Args:
            display (MlxDisplay): Display to draw on.
            pos (Tuple[int, int]): Position to use.

        Returns:
            None: This method does not return a value.
        """
        if self._label:
            display.write_text(pos[0], pos[1], 0xFFFFFFFF, self._label)
