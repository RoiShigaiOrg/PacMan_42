from Engine.Graphics.MlxDisplay import MlxDisplay
from .XpmAlphabet import XpmImage

HEART_FILE = "assets/heart/heart.xpm"
HEART_EMPTY_FILE: str | None = None


class Heart():
    """Show "HEART" at (x, y).
            The MLX the sprite is load of the xpm, drawn on the window,
            over the image:
            it must be written again at every frame."""
    def __init__(self, x: int, y: int, sprite: XpmImage,
                 empty_sprite: XpmImage | None = None, scale: int = 1) -> None:
        """Initialize the Heart.

        Args:
            x (int): Horizontal coordinate.
            y (int): Vertical coordinate.
            sprite (XpmImage): Sprite to display.
            empty_sprite (XpmImage | None): Sprite shown for an unavailable
                life.
            scale (int): Scale factor to apply.

        Returns:
            None: This method does not return a value.
        """
        self.x = x
        self.y = y
        self.scale = scale
        self.__sprite = sprite
        self.full: bool = True
        self.__empty_sprite = empty_sprite

    @property
    def width(self) -> int:
        """Width of the heart in pixels.

        Returns:
            int: Heart width in pixels after scaling.
        """
        return self.__sprite.width * self.scale

    @property
    def height(self) -> int:
        """Height of the heart in pixels.

        Returns:
            int: Heart height in pixels after scaling.
        """
        return self.__sprite.height * self.scale

    def draw(self, display: MlxDisplay) -> None:
        """Draw the heart, if it is to be drawn.

        Args:
            display (MlxDisplay): Display to draw on.

        Returns:
            None: This method does not return a value.
        """
        sprite = self.__sprite if self.full else self.__empty_sprite
        if sprite is not None:
            sprite.draw(display, self.x, self.y, self.scale, {})


class Lives():
    """Show bar of "HEART" at (x, y).
            add a heart or remove a heart,
            and display the correct number of hearts again."""
    def __init__(self, x: int, y: int, max_lives: int, scale: int = 1,
                 gap: int = 6,
                 heart_file: str = HEART_FILE,
                 empty_file: str | None = None) -> None:
        """Initialize the Lives.

        Args:
            x (int): Horizontal coordinate.
            y (int): Vertical coordinate.
            max_lives (int): Maximum number of lives to display.
            scale (int): Scale factor to apply.
            gap (int): Spacing between displayed lives.
            heart_file (str): Path to the life sprite.
            empty_file (str | None): Optional path to the empty-life sprite.

        Returns:
            None: This method does not return a value.
        """
        self.x = x
        self.y = y
        self.scale = scale
        self.gap = gap
        self.sprite = XpmImage(heart_file)
        self.empty = XpmImage(empty_file) if empty_file else None
        step = self.sprite.width * scale + gap
        self.hearts: list[Heart] = [
            Heart(x + index * step, y, self.sprite, self.empty, scale)
            for index in range(max_lives)
        ]
        self.__lives: int = max_lives
        self.__changed: bool = True

    @property
    def width(self) -> int:
        """Width of the whole bar in pixels.

        Returns:
            int: Total width of the heart bar in pixels.
        """
        if not self.hearts:
            return 0
        return (len(self.hearts) * (self.hearts[0].width + self.gap)
                - self.gap)

    @property
    def height(self) -> int:
        """Height of the bar in pixels.

        Returns:
            int: Heart-bar height in pixels.
        """
        return self.hearts[0].height if self.hearts else 0

    def set_lives(self, lives: int) -> None:
        """Fill the first `lives` hearts, empty the others.

        Args:
            lives (int): Number of remaining lives.

        Returns:
            None: This method does not return a value.
        """
        lives = max(0, min(lives, len(self.hearts)))
        if lives == self.__lives:
            return
        self.__lives = lives
        for index, heart in enumerate(self.hearts):
            heart.full = index < lives
        self.__changed = True

    def redraw(self) -> None:
        """Force the next draw (after a clear of the screen).

        Returns:
            None: This method does not return a value.
        """
        self.__changed = True

    def draw(self, display: MlxDisplay, background: int) -> bool:
        """Draw the bar if something changed.

        Args:
            display (MlxDisplay): Display to draw on.
            background (int): Background color to draw.

        Returns:
            bool: Whether the bar was redrawn.
        """
        if not self.__changed:
            return False
        display.fill_rect(self.x, self.y, self.width, self.height,
                          background)
        for heart in self.hearts:
            heart.draw(display)
        self.__changed = False
        return True
