from Engine.FileManager.Loader import EngineConfig, Loader
from Engine.FileManager.JsonHandler import JsonHandler
from pathlib import Path
from typing import cast
from Engine.FileManager.JsonHandler import JsonHandler
from pydantic import Field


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


class GameConfigLoader(Loader):
    """
    GameConfigLoader Class Definition

    This Class is meant to be use with the FileManager Interface
        to load the specified GameConfig File at program initialization
    """

    def __init__(self, file: Path, config: GameConfig | None = None) -> None:
        """ Init Method for the GameConfigLoader """
        if file is None:
            raise ValueError("GameConfigLoader: File is None")
        self.__file = file
<<<<<<< HEAD
        self.__config: GameConfig | None = None
=======
        self.__config: GameConfig | None = config
>>>>>>> 12bed1f870ed88380ca250e54231030c22264975

    def load(self) -> GameConfig:
        """ load Method for the GameConfigLoader """
        data = JsonHandler.load(self.__file)
<<<<<<< HEAD
        self.__config = GameConfig.model_validate(data)
        return self.__config
=======
        return cast(GameConfig, GameConfig.model_validate(data))
>>>>>>> 12bed1f870ed88380ca250e54231030c22264975

    def store(self) -> None:
        """ Store method for the GameConfigLoader """
        if self.__config is None:
            raise ValueError("GameConfigLoader: config is None")
<<<<<<< HEAD
        JsonHandler.update(self.__file, self.__config.model_dump())
=======
        JsonHandler.dump(self.__config.model_dump(mode="json"), self.__file)
>>>>>>> 12bed1f870ed88380ca250e54231030c22264975
