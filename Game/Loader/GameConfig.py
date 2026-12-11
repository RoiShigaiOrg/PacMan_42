from Engine.FileManager.Loader import EngineConfig, Loader
from Engine.FileManager.JsonHandler import JsonHandler, JsonHandlerError
from pathlib import Path
from typing_extensions import Self
from annotated_types import Ge, Le
from pydantic import Field, model_validator, ValidationError
from typing import Any
import sys
MAX_KEY_CODE: int = 0xFFFF

MOVE_KEYS: frozenset[str] = frozenset({"UP", "DOWN", "LEFT", "RIGHT"})


def warn(message: str) -> None:
    """Print a config warning on stderr."""
    print(f"config.json: {message}", file=sys.stderr)


class GameConfig(EngineConfig):
    """ GameConfig Class Declaration, loaded by ConfigLoader in Engine """
    pacgum_points: int = Field(
        default=10, ge=1, le=1000, description="Points for a small pellet")
    super_points: int = Field(
        default=50, ge=1, le=1000, description="Points for pellet power")
    ghost_points: int = Field(
        default=200, ge=1, le=1000, description="Points for ghost")
    lives: int = Field(
        default=3, ge=1, le=10, description="number of live")
    level_time: int = Field(
        default=120, ge=1, le=3600, description="second of level time bonnus")
    extra_life: int = Field(
        default=10000, ge=1, le=1000000, description="score that "
        "give one extra life")
    step_level: int = Field(
        default=3, ge=0, le=100, description="Speed goes up "
        "every step_level levels")
    speed_increase: float = Field(
        default=0.1, ge=0.0, le=1.0, description="increase in speed")
    max_speed: float = Field(
        default=3.0, ge=0.5, le=5.0, description="maximum attainable speed")
    power_duration: float = Field(
        default=10.0, ge=0.5, le=100.0, description="time during power_pellet")
    death_recovery_duration: float = Field(
        default=3.0, ge=0.5, le=10.0, description="time after death")
    max_ghost_combo: int = Field(
        default=3, ge=1, le=10, description="Number of doublings"
        " of ghost_points")
    max_level: int = Field(
        default=10, ge=0, le=100, description="Number of max level possible")
    UP: int = Field(
        default=119, ge=0, le=MAX_KEY_CODE, description="Move up (w)")
    DOWN: int = Field(
        default=115, ge=0, le=MAX_KEY_CODE, description="Move down (s)")
    LEFT: int = Field(
        default=97, ge=0, le=MAX_KEY_CODE, description="Move left (a)")
    RIGHT: int = Field(
        default=100, ge=0, le=MAX_KEY_CODE, description="Move right (d)")

    debug: bool = Field(
        default=False, description="Show the debug information in game")

    @model_validator(mode="before")
    @classmethod
    def clamp_values(cls, data: Any) -> Any:
        """Clamp numbers to their limits, reset wrong types to default."""
        if not isinstance(data, dict):
            return {}
        fixed = dict(data)
        for name, info in cls.model_fields.items():
            if name not in fixed:
                continue
            value = fixed[name]
            if info.annotation in (int, float):
                if isinstance(value, bool) or not isinstance(value, (int,
                                                                     float)):
                    warn(f"{name}: wrong type {value!r}, "
                         f"default {info.default} used")
                    fixed[name] = info.default
                    continue
                if name in MOVE_KEYS:
                    for limit in info.metadata:
                        if ((isinstance(limit, Ge) and value < limit.ge)
                                or (isinstance(limit, Le)
                                    and value > limit.le)):
                            warn(f"{name}: invalid key {value}, "
                                 f"default {info.default} used")
                            fixed[name] = info.default
                    continue
                clamped = value
                for limit in info.metadata:
                    if isinstance(limit, Ge):
                        clamped = max(clamped, limit.ge)
                    elif isinstance(limit, Le):
                        clamped = min(clamped, limit.le)
                if clamped != value:
                    warn(f"{name}: {value} out of range, set to {clamped}")
                fixed[name] = (int(clamped) if info.annotation is int
                               else float(clamped))
            elif info.annotation is bool and not isinstance(value, bool):
                warn(f"{name}: wrong type {value!r}, "
                     f"default {info.default} used")
                fixed[name] = info.default
        return fixed

    @model_validator(mode="after")
    def check_config(self) -> Self:
        """Replace inconsistent settings with defaults."""
        if self.dimension not in self.available_dimension.values():
            fallback = next(iter(self.available_dimension.values()))
            warn(f"dimension {list(self.dimension)} not available, "
                 f"{list(fallback)} used")
            self.dimension = fallback
        keys = [self.UP, self.DOWN, self.LEFT, self.RIGHT]
        if len(set(keys)) != len(keys):
            warn("UP, DOWN, LEFT and RIGHT must be different, "
                 "default keys used")
            fields = type(self).model_fields
            self.UP = fields["UP"].default
            self.DOWN = fields["DOWN"].default
            self.LEFT = fields["LEFT"].default
            self.RIGHT = fields["RIGHT"].default
        return self


class GameConfigLoader(Loader):
    """
    GameConfigLoader Class Definition

    This Class is meant to be use with the FileManager Interface
        to load the specified GameConfig File at program initialization
    """

    def __init__(self, file: Path, config: GameConfig | None = None) -> None:
        """Init Method for the GameConfigLoader.

        Args:
            file (Path): File to load or update.
            config (GameConfig | None): Configuration to load or update.

        Returns:
            None: This method does not return a value.
        """
        if file is None:
            raise ValueError("GameConfigLoader: File is None")
        if file.suffix.lower() != ".json":
            raise ValueError(
                "GameConfigLoader: Wrong file format (expected .json)"
            )
        self.__file = file
        self.__config: GameConfig | None = config

    def load(self) -> GameConfig:
        """Load Method for the GameConfigLoader.

        Returns:
            GameConfig: Loaded Method for the GameConfigLoader.
        """
        try:
            data = JsonHandler.load(self.__file)
        except (OSError, JsonHandlerError) as error:
            warn(f"cannot be read ({error}), default config used")
            data = {}
        if not isinstance(data, dict):
            data = {}
        for _ in range(len(data) + 1):
            try:
                self.__config = GameConfig.model_validate(data)
                return self.__config
            except ValidationError as error:
                for err in error.errors():
                    if err["loc"]:
                        key = err["loc"][0]
                        warn(f"{key}: {err['msg']}, default used")
                    data.pop(key, None)
        self.__config = GameConfig()
        return self.__config

    def store(self) -> None:
        """Store method for the GameConfigLoader.

        Returns:
            None: This method does not return a value.
        """
        if self.__config is None:
            raise ValueError("GameConfigLoader: config is None")
        JsonHandler.update(self.__file, self.__config.model_dump())
