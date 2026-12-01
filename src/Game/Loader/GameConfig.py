from Engine.FileManager.Loader import EngineConfig, Loader
from Engine.FileManager.JsonHandler import JsonHandler
from pathlib import Path


class GameConfig(EngineConfig):
    """ GameConfig Class Declaration, loaded by ConfigLoader in Engine """
    pacgum_points: int
    super_points: int
    ghost_points: int
    lives: int
    level_time: int
    extra_life: int
    step_level: int
    speed_increase: float
    max_speed: float
    power_pellet_points: int
    power_duration: float
    extra_life_score: float
    death_recovery_duration: float
    speed_step_levels: int
    max_ghost_combo: int
    max_level: int


class GameConfigLoader(Loader):
    """
    GameConfigLoader Class Definition

    This Class is meant to be use with the FileManager Interface
        to load the specified GameConfig File at program initialization
    """

    def __init__(self, file: Path) -> None:
        """ Init Method for the GameConfigLoader """
        if file is None:
            raise ValueError("GameConfigLoader: File is None")
        self.__file = file
        self.__config: GameConfig | None = None

    def load(self) -> GameConfig:
        """ load Method for the GameConfigLoader """
        data = JsonHandler.load(self.__file)
        self.__config = GameConfig.model_validate(data)
        return self.__config

    def store(self) -> None:
        """ Store method for the GameConfigLoader """
        if self.__config is None:
            raise ValueError("GameConfigLoader: config is None")
        JsonHandler.update(self.__file, self.__config.model_dump())
