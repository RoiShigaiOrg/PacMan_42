from ..Graphics import MlxDisplay
from typing import Tuple


class Sprite:
    """A sprite containing a copied grid of packed ARGB pixels.

    A sprite is the graphical representation of an entity in the game and can
    be extracted from a section of a SpriteSheet Class.
    """

    def __init__(
            self,
            size: tuple[int, int],
            data: list[list[int]]) -> None:
        """Initialize a sprite with dimensions and packed ARGB pixel rows.

        Args:
            size (tuple[int, int]): Dimensions to use.
            data (list[list[int]]): Data to process or store.

        Returns:
            None: This method does not return a value.
        """
        width, height = size
        if width <= 0 or height <= 0:
            raise ValueError("sprite dimensions must be positive")
        if len(data) != height or any(len(row) != width for row in data):
            raise ValueError("sprite pixel data does not match its dimensions")
        if any(
            pixel < 0 or pixel > 0xFFFFFFFF
            for row in data
            for pixel in row
        ):
            raise ValueError("sprite pixels must be 32-bit values")

        self.__size = size
        self.__pixels = tuple(tuple(row) for row in data)

    @property
    def size(self) -> tuple[int, int]:
        """Return the sprite dimensions as ``(width, height)``.

        Returns:
            tuple[int, int]: the sprite dimensions as ``(width, height)``.
        """
        return self.__size

    @size.setter
    def size(self, value: tuple[int, int]) -> None:
        """Set dimensions when they continue to match the pixel data.

        Args:
            value (tuple[int, int]): Value to apply or return.

        Returns:
            None: This method does not return a value.
        """
        width, height = value
        if width <= 0 or height <= 0:
            raise ValueError("sprite dimensions must be positive")
        if (
            height != len(self.__pixels)
            or width != len(self.__pixels[0])
        ):
            raise ValueError("sprite dimensions must match its pixel data")
        self.__size = value

    @property
    def pixels(self) -> tuple[tuple[int, ...], ...]:
        """Return the immutable rows of packed ``0xAARRGGBB`` pixels.

        Returns:
            tuple[tuple[int, ...], ...]: the immutable rows of packed
                ``0xAARRGGBB`` pixels.
        """
        return self.__pixels

    def draw(
            self,
            display: MlxDisplay,
            pos: Tuple[int, int],
            size: tuple[int, int] | None = None,
    ) -> None:
        """Draw at display pixels, optionally scaling to ``size``.

        Args:
            display (MlxDisplay): Display to draw on.
            pos (Tuple[int, int]): Position to use.
            size (tuple[int, int] | None): Dimensions to use.

        Returns:
            None: This method does not return a value.
        """
        src_w, src_h = self.size
        dst_w, dst_h = self.size if size is None else size
        if dst_w <= 0 or dst_h <= 0:
            raise ValueError("sprite draw dimensions must be positive")

        for dy in range(dst_h):
            src_y = min(
                src_h - 1,
                ((2 * dy + 1) * src_h) // (2 * dst_h),
            )
            for dx in range(dst_w):
                src_x = min(
                    src_w - 1,
                    ((2 * dx + 1) * src_w) // (2 * dst_w),
                )
                color = self.pixels[src_y][src_x]

                if color >> 24 == 0:
                    continue
                display.draw_pixel(pos[0] + dx, pos[1] + dy, color)
