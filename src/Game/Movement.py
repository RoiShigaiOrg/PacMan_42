"""Resolution-independent movement tuning for the game."""

# The 21-cell map uses 41-pixel cells at the default 1080p resolution.
CELL_SIZE_AT_1080P: float = 41.0

PLAYER_SPEED_CELLS_PER_SECOND: float = 176.0 / CELL_SIZE_AT_1080P
GHOST_SPEED_CELLS_PER_SECOND: float = 100.0 / CELL_SIZE_AT_1080P
DEFAULT_GHOST_SPEED_CELLS_PER_SECOND: float = 160.0 / CELL_SIZE_AT_1080P
RETURNING_GHOST_SPEED_CELLS_PER_SECOND: float = 140.0 / CELL_SIZE_AT_1080P
