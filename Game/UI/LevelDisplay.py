from Engine.Graphics.MlxDisplay import MlxDisplay

WHITE: int = 0xFFFFFFFF


class LevelDisplay:
    """
        Show the current level when the
            game has a last level (Arcade mode).
            The text is written with write_text over the image:
            it must be drawn at every frame, after display.render().
    """

    def __init__(
            self, x: int, y: int, label: str = "LEVEL",
            color: int = WHITE) -> None:
        """ Init Method of the LevelDisplay Class """
        self.x = x
        self.y = y
        self.label = label
        self.color = color
        self.__text: str = ""
        self.set_level(1)

    def set_level(self, level: int, max_level: int | None = None) -> None:
        """ Prepare the text: max_level is shown only when it is given """
        if max_level is None:
            self.__text = f"{self.label} {level}"
        else:
            self.__text = f"{self.label} {level}/{max_level}"

    def hide(self) -> None:
        """ Show nothing (Infinity mode has no level limit to show) """
        self.__text = ""

    def draw(self, display: MlxDisplay) -> None:
        """ Write the text (at every frame, after display.render()) """
        if self.__text:
            display.write_text(self.x, self.y, self.color, self.__text)
