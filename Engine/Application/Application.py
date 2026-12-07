from typing import Protocol

from ..InputHandler import InputHandler


class Application(Protocol):
    """
        Application Class Definition

        The Application Class is a template representing
            what should be a GameClass / Project that can
            be run by the engine.

        The philosophy of this is to separate the engine that run
            the game from the game being run by the engine.
    """

    def update(
            self, delta_time: float, input_handler: InputHandler
    ) -> None:
        """Update method of the Application.

        Args:
            delta_time (float): Elapsed time for this update.
            input_handler (InputHandler): Input handler to read input from.

        Returns:
            None: This method does not return a value.
        """
        ...

    def render(self) -> None:
        """Render method to render the actual frame in the window.

        Returns:
            None: This method does not return a value.
        """
        ...
