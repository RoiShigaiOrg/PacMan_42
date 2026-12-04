from abc import ABC, abstractmethod
from typing import Protocol, Tuple

from ...InputHandler import InputHandler


Region = tuple[int, int, int, int]


class _DirtyRegionDisplay(Protocol):
    @property
    def width(self) -> int:
        """Return the current scene width in pixels.

        Returns:
            int: the current scene width in pixels.
        """
        ...

    @property
    def height(self) -> int:
        """Return the current scene height in pixels.

        Returns:
            int: the current scene height in pixels.
        """
        ...

    def restore_region(
            self,
            snapshot: bytes,
            x: int,
            y: int,
            width: int,
            height: int,
    ) -> None:
        """Restore a screen region from the backing buffer.

        Args:
            snapshot (bytes): State snapshot to restore or compare.
            x (int): Horizontal coordinate.
            y (int): Vertical coordinate.
            width (int): Width in pixels.
            height (int): Height in pixels.

        Returns:
            None: This method does not return a value.
        """
        ...


class Scene(ABC):
    """
        Screen Abstract Class Definition

        This class is used to create different screen with their own behaviour
            and to be managed by the ScreenManager
    A screen only owns its rendering behavior. The manager owns the window,
    frame buffer, and frame lifecycle.
    """

    def __init__(self) -> None:
        """Initialize shared state for scenes that render dirty regions.

        Returns:
            None: This method does not return a value.
        """
        self.__dirty_regions: list[Region] = []

    @abstractmethod
    def render(self) -> None:
        """Render this screen into the shared MLX screen buffer.

        Returns:
            None: This method does not return a value.
        """
        ...

    @abstractmethod
    def render_on_change(self) -> None:
        """Render method called when scene Manager change the scene This
        method is used to optimize performance, avoiding to render background
        element/unchanged elements infinitely in the render loop method.

        Returns:
            None: This method does not return a value.
        """
        ...

    @abstractmethod
    def update(
            self, delta_time: float, input_handler: InputHandler
    ) -> None:
        """Update this screen using the current frame's input state.

        Args:
            delta_time (float): Elapsed time for this update.
            input_handler (InputHandler): Input handler to read input from.

        Returns:
            None: This method does not return a value.
        """
        ...

    def on_exit(self) -> None:
        """Run scene-specific work before this scene is left.

        Returns:
            None: This method does not return a value.
        """

    def on_resolution_changed(self) -> None:
        """Refresh cached layout after its display changes dimensions.

        Returns:
            None: This method does not return a value.
        """

    def movement_region(
            self,
            size: Tuple[int, int],
            pos: Tuple[int, int]) -> Region:
        """Return the rectangle occupied by the moving object.

        Args:
            size (Tuple[int, int]): Dimensions to use.
            pos (Tuple[int, int]): Position to use.

        Returns:
            Region: the rectangle occupied by the moving object.
        """
        return (pos[0], pos[1], size[0], size[1])

    @property
    def dirty_regions(self) -> tuple[Region, ...]:
        """Return the independent regions pending restoration and redraw.

        Returns:
            tuple[Region, ...]: the independent regions pending restoration
                and redraw.
        """
        return tuple(self.__dirty_regions)

    def mark_dirty(self, *regions: Region) -> None:
        """Record changed rectangles, merging only overlapping areas.

        Args:
            *regions (Region): Regions to process.

        Returns:
            None: This method does not return a value.
        """
        for region in regions:
            if region[2] <= 0 or region[3] <= 0:
                continue

            pending = region
            index = 0
            while index < len(self.__dirty_regions):
                existing = self.__dirty_regions[index]
                overlaps = (
                    pending[0] < existing[0] + existing[2]
                    and existing[0] < pending[0] + pending[2]
                    and pending[1] < existing[1] + existing[3]
                    and existing[1] < pending[1] + pending[3]
                )
                if not overlaps:
                    index += 1
                    continue

                pending = self.union_regions(pending, existing)
                self.__dirty_regions.pop(index)
                index = 0
            self.__dirty_regions.append(pending)

    def mark_full_screen_dirty(self, display: _DirtyRegionDisplay) -> None:
        """Invalidate the complete display, for initialization or reset.

        Args:
            display (_DirtyRegionDisplay): Display to draw on.

        Returns:
            None: This method does not return a value.
        """
        self.mark_dirty((0, 0, display.width, display.height))

    def restore_dirty_regions(
            self, display: _DirtyRegionDisplay, snapshot: bytes
    ) -> tuple[Region, ...]:
        """Restore and return every pending region without clearing them.

        Args:
            display (_DirtyRegionDisplay): Display to draw on.
            snapshot (bytes): State snapshot to restore or compare.

        Returns:
            tuple[Region, ...]: Regions restored to the display.
        """
        regions = self.dirty_regions
        for x, y, width, height in regions:
            display.restore_region(snapshot, x, y, width, height)
        return regions

    def clear_dirty_regions(self) -> None:
        """Clear invalidated regions after their contents have been redrawn.

        Returns:
            None: This method does not return a value.
        """
        self.__dirty_regions.clear()

    def union_regions(
            self,
            current: Region | None,
            *regions: Region,
    ) -> Region:
        """Return one region containing all supplied dirty regions.

        Args:
            current (Region | None): Current value to process.
            *regions (Region): Regions to process.

        Returns:
            Region: one region containing all supplied dirty regions.
        """
        all_regions = list(regions)
        if current is not None:
            all_regions.append(current)

        left = min(region[0] for region in all_regions)
        top = min(region[1] for region in all_regions)
        right = max(region[0] + region[2] for region in all_regions)
        bottom = max(region[1] + region[3] for region in all_regions)
        return left, top, right - left, bottom - top

    def intersects_regions(
            self,
            target: tuple[int, int, int, int],
            regions: tuple[tuple[int, int, int, int], ...],
    ) -> bool:
        """Method to check if a region intersect with other region.

        Args:
            target (tuple[int, int, int, int]): Target position to reach.
            regions (tuple[tuple[int, int, int, int], ...]): Regions to
                process.

        Returns:
            bool: Whether the operation succeeded.
        """
        x, y, width, height = target
        return any(
            x < rx + rwidth
            and rx < x + width
            and y < ry + rheight
            and ry < y + height
            for rx, ry, rwidth, rheight in regions
        )
