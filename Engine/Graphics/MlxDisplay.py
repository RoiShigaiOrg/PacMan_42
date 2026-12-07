from __future__ import annotations

from typing import Any, Tuple, Literal


class MlxDisplay:
    """
        MlxDisplay is where we can construct an image
            before pushing it into the MlxWindow
    """

    def __init__(
            self,
            session: Any,
            image_ptr: Any,
            mlx_ptr: Any,
            window_ptr: Any,
            dimension: Tuple[int, int]) -> None:
        """Init Method of the MlxDisplay Class.

        Args:
            session (Any): MLX session used for graphics operations.
            image_ptr (Any): Pointer to the MLX image.
            mlx_ptr (Any): Pointer to the active MLX instance.
            window_ptr (Any): Pointer to the native window.
            dimension (Tuple[int, int]): Window or display dimensions.

        Returns:
            None: This method does not return a value.
        """
        self.__session = session
        self.__dimension = dimension
        self.__mlx_ptr = mlx_ptr
        self.__image = image_ptr
        self.__window_ptr = window_ptr
        self.__image_destroyed = False
        self.__width = dimension[0]
        self.__height = dimension[1]
        try:
            (
                self.__data,
                self.__bits_per_pixel,
                self.__stride,
                self.__format,
            ) = self.__session.mlx_get_data_addr(image_ptr)
        except Exception:
            self.__session.mlx_destroy_image(mlx_ptr, image_ptr)
            self.__image_destroyed = True
            raise
        if self.__bits_per_pixel != 32:
            self.__session.mlx_destroy_image(
                    mlx_ptr, image_ptr
                    )
            self.__image_destroyed = True
            raise RuntimeError("MLX screen buffer is not a 32-bit image")

    @property
    def width(self) -> int:
        """Return the screen width in pixels.

        Returns:
            int: the screen width in pixels.
        """
        return self.__width

    @property
    def height(self) -> int:
        """Return the screen height in pixels.

        Returns:
            int: the screen height in pixels.
        """
        return self.__height

    def size(self) -> tuple[int, int]:
        """Return ``(width, height)`` in pixels.

        Returns:
            tuple[int, int]: ``(width, height)`` in pixels.
        """
        return self.__width, self.__height

    def render(self) -> None:
        """Render the actual image to the window.

        Returns:
            None: This method does not return a value.
        """
        self.__session.mlx_put_image_to_window(
                self.__mlx_ptr,
                self.__window_ptr,
                self.__image,
                0, 0
                )

    def clear_window(self) -> None:
        """Clear the shared window backbuffer, not just this image buffer.

        Returns:
            None: This method does not return a value.
        """
        self.__session.mlx_clear_window(
                self.__mlx_ptr,
                self.__window_ptr,
                )

    def relative_width(self, x: float) -> int:
        """Utils method for converting relative position into raw pixel x
        coord.

        Args:
            x (float): Horizontal coordinate.

        Returns:
            int: Pixel width corresponding to the relative coordinate.
        """
        return int(self.__width * x)

    def relative_height(self, y: float) -> int:
        """Utils method for converting relative position into raw pixel y
        coord.

        Args:
            y (float): Vertical coordinate.

        Returns:
            int: Pixel height corresponding to the relative coordinate.
        """
        return int(self.__height * y)

    def draw_pixel(self, x: int, y: int, color: int) -> None:
        """Write one ARGB pixel to the persistent screen buffer.

        Args:
            x (int): Horizontal coordinate.
            y (int): Vertical coordinate.
            color (int): Color to apply.

        Returns:
            None: This method does not return a value.
        """
        if not 0 <= x < self.__width or not 0 <= y < self.__height:
            return
        if not 0 <= color <= 0xFFFFFFFF:
            raise ValueError("color must be a 32-bit unsigned integer")

        offset = y * self.__stride + x * (self.__bits_per_pixel // 8)
        byte_order: Literal["little", "big"] = (
            "little" if self.__format == 0 else "big"
        )
        self.__data[offset:offset + 4] = color.to_bytes(4, byte_order)

    def clear(self, color: int = 0x00000000) -> None:
        """Fill the entire persistent buffer with an ARGB color.

        Args:
            color (int): Color to apply.

        Returns:
            None: This method does not return a value.
        """
        if not 0 <= color <= 0xFFFFFFFF:
            raise ValueError("color must be a 32-bit unsigned integer")

        byte_order: Literal["little", "big"] = (
            "little" if self.__format == 0 else "big"
        )
        pixel = color.to_bytes(4, byte_order)
        for y in range(self.__height):
            row_start = y * self.__stride
            row_end = row_start + self.__width * 4
            self.__data[row_start:row_end] = pixel * self.__width

    def fill_rect(
            self,
            x: int,
            y: int,
            width: int,
            height: int,
            color: int,
    ) -> None:
        """Fill a clipped rectangle using row-sized memory writes.

        Args:
            x (int): Horizontal coordinate.
            y (int): Vertical coordinate.
            width (int): Width in pixels.
            height (int): Height in pixels.
            color (int): Color to apply.

        Returns:
            None: This method does not return a value.
        """
        if not 0 <= color <= 0xFFFFFFFF:
            raise ValueError("color must be a 32-bit unsigned integer")
        if width <= 0 or height <= 0:
            return

        left = max(0, x)
        top = max(0, y)
        right = min(self.__width, x + width)
        bottom = min(self.__height, y + height)
        if left >= right or top >= bottom:
            return

        byte_order: Literal["little", "big"] = (
            "little" if self.__format == 0 else "big"
        )
        pixel = color.to_bytes(4, byte_order)
        row_pixels = pixel * (right - left)
        for row in range(top, bottom):
            row_start = row * self.__stride + left * 4
            self.__data[row_start:row_start + len(row_pixels)] = row_pixels

    def snapshot(self) -> bytes:
        """Return a copy of the complete image buffer for layer caching.

        Returns:
            bytes: a copy of the complete image buffer for layer caching.
        """
        return bytes(self.__data)

    def write_text(
            self,
            pos_x: int,
            pos_y: int,
            color: int,
            text: str) -> None:
        """Method to write string to the display.

        Args:
            pos_x (int): Horizontal position.
            pos_y (int): Vertical position.
            color (int): Color to apply.
            text (str): Text to process or display.

        Returns:
            None: This method does not return a value.
        """
        if not 0 <= pos_x < self.__width or not 0 <= pos_y < self.__height:
            raise ValueError("'write text': No valid coordonates...")
        if not text:
            raise ValueError("'write text: Empty string'")
        self.__session.mlx_string_put(
                self.__mlx_ptr, self.__window_ptr, pos_x, pos_y, color, text
                )

    def restore_region(
            self,
            snapshot: bytes,
            x: int,
            y: int,
            width: int,
            height: int,
    ) -> None:
        """Restore a clipped region from a compatible image snapshot.

        Args:
            snapshot (bytes): State snapshot to restore or compare.
            x (int): Horizontal coordinate.
            y (int): Vertical coordinate.
            width (int): Width in pixels.
            height (int): Height in pixels.

        Returns:
            None: This method does not return a value.
        """
        if len(snapshot) != len(self.__data):
            raise ValueError("snapshot does not match display size")
        if width <= 0 or height <= 0:
            return

        left = max(0, x)
        top = max(0, y)
        right = min(self.__width, x + width)
        bottom = min(self.__height, y + height)
        if left >= right or top >= bottom:
            return

        row_width = (right - left) * 4
        for row in range(top, bottom):
            row_start = row * self.__stride + left * 4
            self.__data[row_start:row_start + row_width] = snapshot[
                row_start:row_start + row_width
            ]

    def close(self) -> None:
        """Close the Window link to this Display.

        Returns:
            None: This method does not return a value.
        """
        self.__session.mlx_loop_exit(self.__mlx_ptr)

    def swap_buffer(self, other: MlxDisplay) -> None:
        """Swap image resources while preserving this display's identity.

        Args:
            other (MlxDisplay): Vector to combine with this one.

        Returns:
            None: This method does not return a value.
        """
        if self.__session is not other.__session:
            raise ValueError("displays must use the same MLX session")
        if self.__mlx_ptr is not other.__mlx_ptr:
            raise ValueError("displays must use the same MLX context")

        current_resources = (
            self.__dimension,
            self.__image,
            self.__window_ptr,
            self.__width,
            self.__height,
            self.__data,
            self.__bits_per_pixel,
            self.__stride,
            self.__format,
            self.__image_destroyed,
        )
        replacement_resources = (
            other.__dimension,
            other.__image,
            other.__window_ptr,
            other.__width,
            other.__height,
            other.__data,
            other.__bits_per_pixel,
            other.__stride,
            other.__format,
            other.__image_destroyed,
        )
        (
            self.__dimension,
            self.__image,
            self.__window_ptr,
            self.__width,
            self.__height,
            self.__data,
            self.__bits_per_pixel,
            self.__stride,
            self.__format,
            self.__image_destroyed,
        ) = replacement_resources
        (
            other.__dimension,
            other.__image,
            other.__window_ptr,
            other.__width,
            other.__height,
            other.__data,
            other.__bits_per_pixel,
            other.__stride,
            other.__format,
            other.__image_destroyed,
        ) = current_resources

    def destroy_image(self) -> None:
        """Release this display's MLX image exactly once.

        Returns:
            None: This method does not return a value.
        """
        if self.__image_destroyed:
            return
        self.__session.mlx_destroy_image(self.__mlx_ptr, self.__image)
        self.__image_destroyed = True

    def fill(self, color: int) -> None:
        """Fill the entire Display with a given color.

        Args:
            color (int): Color to apply.

        Returns:
            None: This method does not return a value.
        """
        for y in range(self.__height):
            for x in range(self.__width):
                self.draw_pixel(x, y, color)
