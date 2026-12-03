from .Loader import Loader
from pathlib import Path
from typing import List, Dict
from pydantic import BaseModel, ConfigDict, Field, PositiveInt, model_validator
from typing import cast
from ..FileManager.JsonHandler import JsonHandler


Size = tuple[PositiveInt, PositiveInt]

MAX_KEY_CODE: int = 0xFFFF


class EngineConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    dimension: Size = Field(
        default=(1920, 1080),
        description="Window size in pixels: [width, height]")
    available_dimension: dict[str, Size] = Field(
        default_factory=lambda: {
            "720": (1280, 720),
            "1080": (1920, 1080),
            "1440": (2560, 1440),
            "2160": (3840, 2160),
        },
        min_length=1,
        description="Resolutions offered in the options, by name")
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
    def check_config(self) -> "EngineConfig":
        """ Settings that depend on each other """
        if self.dimension not in self.available_dimension.values():
            raise ValueError(
                f"dimension {list(self.dimension)} is not in "
                "available_dimension")
        keys = [self.UP, self.DOWN, self.LEFT, self.RIGHT]
        if len(set(keys)) != len(keys):
            raise ValueError("UP, DOWN, LEFT and RIGHT must be 4 different "
                             "keys")
        return self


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
