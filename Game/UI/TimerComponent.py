from Engine.Graphics.MlxDisplay import MlxDisplay

WHITE: int = 0xFFFFFFFF


class PlayTimer:
    """
        PlayTimer Class Definition

        Show the elapsed time in the current level: "TIME 3:42".
            The leaderboard stores the total game play time separately.
            The text is written with write_text over the image:
            it must be drawn at every frame, after display.render().
    """

    def __init__(
            self, x: int, y: int, label: str = "TIME",
            color: int = WHITE) -> None:
        """Init Method of the PlayTimer Class.

        Args:
            x (int): Horizontal coordinate.
            y (int): Vertical coordinate.
            label (str): Label to display.
            color (int): Color to apply.

        Returns:
            None: This method does not return a value.
        """
        self.x = x
        self.y = y
        self.label = label
        self.color = color
        self.__text: str = ""
        self.set_time(0.0)

    def set_time(self, seconds: float) -> None:
        """Prepare the text from the seconds played.

        Args:
            seconds (float): Duration in seconds.

        Returns:
            None: This method does not return a value.
        """
        minutes, secs = divmod(max(0, int(seconds)), 60)
        self.__text = f"{self.label} {minutes}:{secs:02d}"

    def draw(self, display: MlxDisplay) -> None:
        """Write the text (at every frame, after display.render()).

        Args:
            display (MlxDisplay): Display to draw on.

        Returns:
            None: This method does not return a value.
        """
        display.write_text(self.x, self.y, self.color, self.__text)
