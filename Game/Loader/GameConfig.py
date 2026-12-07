from Engine.FileManager.Loader import EngineConfig, Loader
from Engine.FileManager.JsonHandler import JsonHandler
from pathlib import Path
from typing_extensions import Self
from pydantic import Field, model_validator
MAX_KEY_CODE: int = 0xFFFF


class GameConfig(EngineConfig):
    """ GameConfig Class Declaration, loaded by ConfigLoader in Engine """
    pacgum_points: int = Field(
        default=10, ge=0, le=1000, description="Points for a small pellet")
    super_points: int = Field(
        default=50, ge=0, le=1000, description="Points for pellet power")
    ghost_points: int = Field(
        default=200, ge=0, le=1000, description="Points for ghost")
    lives: int = Field(
        default=3, ge=0, le=10, description="number of live")
    level_time: int = Field(
        default=120, ge=0, le=3600, description="second of level time bonnus")
    extra_life: int = Field(
        default=10000, ge=0, le=1000000, description="score that "
        "give one extra life")
    step_level: int = Field(
        default=3, ge=0, le=100, description="Speed goes up "
        "every step_level levels")
    speed_increase: float = Field(
        default=0.1, ge=0.0, le=1.0, description="increase in speed")
    max_speed: float = Field(
        default=3.0, ge=0.0, le=5.0, description="maximum attainable speed")
    power_duration: float = Field(
        default=10.0, ge=0.0, le=100.0, description="time during power_pellet")
    death_recovery_duration: float = Field(
        default=3.0, ge=0.0, le=10.0, description="time after death")
    max_ghost_combo: int = Field(
        default=3, ge=0, le=10, description="Number of doublings"
        " of ghost_points")
    max_level: int = Field(
        default=10, ge=0, le=100, description="Number of max level possible")
    UP: int = Field(
        default=122, ge=0, le=MAX_KEY_CODE, description="Move up (z)")
    DOWN: int = Field(
        default=115, ge=0, le=MAX_KEY_CODE, description="Move down (s)")
    LEFT: int = Field(
        default=113, ge=0, le=MAX_KEY_CODE, description="Move left (q)")
    RIGHT: int = Field(
        default=100, ge=0, le=MAX_KEY_CODE, description="Move right (d)")

    debug: bool = Field(
        default=False, description="Show the debug information in game")

    @model_validator(mode="after")
    def check_config(self) -> Self:
        """Settings that depend on each other.

        Returns:
            Self: The validated game configuration.
        """
        if self.dimension not in self.available_dimension.values():
            raise ValueError(
                f"dimension {list(self.dimension)} is not in "
                "available_dimension")
        keys = [self.UP, self.DOWN, self.LEFT, self.RIGHT]
        if len(set(keys)) != len(keys):
            raise ValueError("UP, DOWN, LEFT and RIGHT must be 4 different "
                             "keys")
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
        data = JsonHandler.load(self.__file)
        self.__config = GameConfig.model_validate(data)
        return self.__config

    def store(self) -> None:
        """Store method for the GameConfigLoader.

        Returns:
            None: This method does not return a value.
        """
        if self.__config is None:
            raise ValueError("GameConfigLoader: config is None")
        JsonHandler.update(self.__file, self.__config.model_dump())
