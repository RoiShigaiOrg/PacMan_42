from .Loader import Loader
from pathlib import Path
from typing import Any
from Engine.FileManager.JsonHandler import JsonHandler, JsonHandlerError
from pydantic import BaseModel, Field, ValidationError


class ScoreEntry(BaseModel):
    login: str | None = Field(min_length=1,
                              max_length=10, pattern=r"^[A-Za-z0-9 ]+$")
    score: int = Field(ge=0)
    time: int = Field(ge=0)


class ScoreModel(BaseModel):
    scores: list[ScoreEntry] = Field(default_factory=list)


class ScoreLoader(Loader):
    """
        ScoreLoader Class Definition

        The ScoreLoader Class is the loader specialized for
            loading and storing the Player Score leader Board
            in a JSON file.
    """
    def __init__(
            self,
            score_file: Path,
            score: dict[str, Any] | None = None) -> None:
        """Init Method of the ScoreLoader.

        Args:
            score_file (Path): Path to the score file.
            score (dict[str, Any] | None): Score value to store.

        Returns:
            None: This method does not return a value.
        """
        self.__file: Path = score_file
        self.__score: dict[str, Any] | None = score

    def load(self) -> dict[str, Any]:
        """Load method for the ScoreLoader.

        Returns:
            dict[str, Any]: Loaded method for the ScoreLoader.
        """
        try:
            data = JsonHandler.load(self.__file)
            if isinstance(data, list):
                data = {"scores": data}
            model = ScoreModel.model_validate(data)
        except (OSError, ValidationError, JsonHandlerError):
            model = ScoreModel()
        result = model.model_dump()
        if not self.__file.exists():
            self.__write(result)
        return result

    def store(self) -> None:
        """Store the score into a JSON file.

        Returns:
            None: This method does not return a value.
        """
        if self.__score is None:
            raise ValueError("ScoreLoader: Score is None")
        ScoreEntry.model_validate(self.__score)
        data = self.load()
        scores = data["scores"]
        scores.append(dict(self.__score))
        scores.sort(key=lambda entry: int(entry.get("score", 0)),
                    reverse=True)
        data["scores"] = scores[:10]
        self.__write(data)

    def __write(self, data: dict[str, Any]) -> None:
        """Save the leaderboard in the JSON file."""
        self.__file.parent.mkdir(parents=True, exist_ok=True)
        JsonHandler.dump(data, self.__file)
