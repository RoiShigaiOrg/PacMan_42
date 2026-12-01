from .Loader import Loader
from pathlib import Path
from typing import List, Dict
from pydantic import BaseModel, ConfigDict
from Engine.FileManager.JsonHandler import JsonHandler


class EngineConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    dimension: List[int]
    available_dimension: Dict[str, List[int]]
    UP: int
    DOWN: int
    LEFT: int
    RIGHT: int
    debug: bool


class ConfigLoader(Loader):
    """
        ConfigLoader Class definition

        This Loader is used to load the config file for the Engine and
            Project Initialization.
    """

    def __init__(
            self,
            config_file: Path,
            data: EngineConfig | None = None) -> None:
        """ Init Method of ConfigLoader """
        if config_file is None:
            raise ValueError("ConfigLoader: File is None")
        self.__file: Path = config_file
        self.__data: EngineConfig | None = data

    def load(self) -> EngineConfig:
        """ Load the config from the JSON config file """
        data = JsonHandler.load(self.__file)
        self.__data = EngineConfig.model_validate(data)
        return self.__data

    def store(self) -> None:
        """ Write the actual config into the JSON config file """
        if self.__data is None:
            raise ValueError("ConfigLoader: Data is None")
        JsonHandler.update(self.__file, self.__data.model_dump())
