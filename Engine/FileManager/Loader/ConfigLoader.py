from .Loader import Loader
from pathlib import Path
from pydantic import BaseModel, ConfigDict, Field, PositiveInt
from ..JsonHandler import JsonHandler


Size = tuple[PositiveInt, PositiveInt]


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
        """Init Method of ConfigLoader.

        Args:
            config_file (Path): Path to the configuration file.
            data (EngineConfig | None): Data to process or store.

        Returns:
            None: This method does not return a value.
        """
        if config_file is None:
            raise ValueError("ConfigLoader: File is None")
        if not config_file.suffix == '.json':
            raise ValueError(
                    "ConfigLoader: Wrong file format (expecting .json)"
                )
        self.__file: Path = config_file
        self.__data: EngineConfig | None = data

    def load(self) -> EngineConfig:
        """Load the config from the JSON config file.

        Returns:
            EngineConfig: Loaded the config from the JSON config file.
        """
        data = JsonHandler.load(self.__file)
        self.__data = EngineConfig.model_validate(data)
        return self.__data

    def store(self) -> None:
        """Write the actual config into the JSON config file.

        Returns:
            None: This method does not return a value.
        """
        if self.__data is None:
            raise ValueError("ConfigLoader: Data is None")
        JsonHandler.update(self.__file, self.__data.model_dump())
