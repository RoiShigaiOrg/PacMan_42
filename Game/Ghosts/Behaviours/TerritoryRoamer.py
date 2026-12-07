from __future__ import annotations

import random

from .Behaviour import BehaviourContext


class TerritoryRoamer:
    """Keep one roam destination until the ghost reaches it."""

    def __init__(self) -> None:
        """Initialize the TerritoryRoamer.

        Returns:
            None: This method does not return a value.
        """
        self._target: tuple[int, int] | None = None

    def reset(self) -> None:
        """Reset the roaming target and territory state.

        Returns:
            None: This method does not return a value.
        """
        self._target = None

    def target_plan(
            self,
            context: BehaviourContext,
            ghost_cell: tuple[int, int],
    ) -> tuple[tuple[int, int], frozenset[tuple[int, int]] | None]:
        """Choose a target within the ghost’s roaming territory.

        Args:
            context (BehaviourContext): State used to choose the behavior
                result.
            ghost_cell (tuple[int, int]): Ghost’s current map cell.

        Returns:
            tuple[tuple[int, int], frozenset[tuple[int, int]] | None]:
                Target cell and allowed territory.
        """
        territory = context.ghost.roam_territory
        if not territory:
            return context.ghost.origin, None

        if ghost_cell not in territory:
            self._target = context.ghost.origin
            return self._target, None

        if self._target is None or context.ghost.path_complete:
            candidates = tuple(
                cell for cell in territory if cell != ghost_cell
            )
            self._target = random.choice(candidates or territory)
        return self._target, frozenset(territory)
