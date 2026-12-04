from Engine.Graphics.MlxDisplay import MlxDisplay


class Score():
    """ Show "SCORE  1230" at (x, y) with write_text.
            The MLX text is drawn on the window, over the image:
            it must be written again at every frame."""
    def __init__(self, x: int, y: int,
                 color: int, label: str = "SCORE",
                 digits: int = 6) -> None:
        """Initialize the Score.

        Args:
            x (int): Horizontal coordinate.
            y (int): Vertical coordinate.
            color (int): Color to apply.
            label (str): Label to display.
            digits (int): Number of score digits to display.

        Returns:
            None: This method does not return a value.
        """
        self.x = x
        self.y = y
        self.label = label
        self.color = color
        self.digits = digits
        self.__text: str = ""
        self.set_score(0)

    def set_score(self, score: int) -> None:
        """Add the score.

        Args:
            score (int): Score value to store.

        Returns:
            None: This method does not return a value.
        """
        self.__text = f"{self.label}  {score:>{self.digits}}"

    def draw(self, display: MlxDisplay) -> None:
        """Write the score.

        Args:
            display (MlxDisplay): Display to draw on.

        Returns:
            None: This method does not return a value.
        """
        display.write_text(self.x,
                           self.y, self.color, self.__text)
