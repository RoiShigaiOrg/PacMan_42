from abc import ABC, abstractmethod
from enum import Enum
from pathlib import Path
from typing import ClassVar
import random

PELLET_POINTS: int = 10
BONUS_LIFE_POINT: int = 2000
POWER_PELLET_POINTS: int = 50
POWER_DURATION: float = 10.0
GHOST_POINTS: tuple[int, ...] = (200, 400, 800, 1600)
EXTRA_LIFE_SCORE: int = 10000
LEVEL_TIME: float = 120.0
DEATH_RECOVERY_DURATION: float = 3.0
SPEED_STEP_LEVELS: int = 3
SPEED_INCREASE: float = 0.1
MAX_SPEED = 3.0


class PacManState(Enum):
    NORMAL = 1
    SUPER = 2
    DEAD = 3


class GameMode(Enum):
    """How the game is played."""

    NORMAL = "normal"
    INFINITE = "infinite"


class GameState(ABC):
    """
        GameState Abstract Class Definition

        Everything that is the same in every game mode:
            score, lives, level, timers, speed, power mode, death.
        What changes from one mode to the other is abstract and
            written in the child classes (ArcadeMode, InfinityMode).
    """

    SCORE_FILE: ClassVar[Path]

    def __init__(self, lives: int = 3) -> None:
        """init class variables"""
        self.__start_lives = lives
        self.__cheat: bool = False
        self.running: bool = True
        self.reset_stats()
        self._seed: int = 56

    @property
    @abstractmethod
    def mode(self) -> GameMode:
        """ The game mode of this class """

    @abstractmethod
    def has_won(self) -> bool:
        """ True when the game is won (never in some modes) """

    @property
    def score_file(self) -> Path:
        """ The leaderboard file of this mode """
        return self.SCORE_FILE

    def reset_stats(self) -> None:
        """ initialize variables for the start of a game/level"""
        self.lives: int = self.__start_lives
        self._speed: float = 1.0
        self.level_time: float = LEVEL_TIME
        self.scores: int = 0
        self.level: int = 1
        self.ghost_combo: int = 0
        self.extra_life_given: bool = False
        self.state: PacManState = PacManState.NORMAL
        self._death_recovery_remaining: float = 0.0
        self.play_time: float = 0.0
        self._power_remaining: float = 0.0
        self.perfect: bool = False

    @property
    def speed(self) -> float:
        """Speed multiplier applied to every entity (player, ghosts...)."""
        return self._speed

    @speed.setter
    def speed(self, value: float) -> None:
        if value <= 0:
            raise ValueError(f"speed must be positive, not {value}")
        self._speed = min(value, MAX_SPEED)

    def time_in_level(self, delta_time: float) -> None:
        """Call once per frame: the time left goes down to 0."""
        self.play_time += delta_time
        if self.level_time <= 0:
            return
        self.level_time = max(0.0, self.level_time - delta_time)

    def add_point(self, points: int) -> None:
        """ increases the score"""
        self.scores += points
        if not self.extra_life_given and self.scores >= EXTRA_LIFE_SCORE:
            self.lives += 1
            self.extra_life_given = True
        elif (not self.extra_life_given
              and self.scores >= EXTRA_LIFE_SCORE
              and self.lives == 4):
            self.scores += BONUS_LIFE_POINT

    def eat_pac_dot(self) -> None:
        """add value point of pellet"""
        self.add_point(PELLET_POINTS)

    def eat_fruit(self) -> None:
        """ add value point of power by pellet"""
        self.add_point(POWER_PELLET_POINTS)
        if self.state is not PacManState.DEAD:
            self.state = PacManState.SUPER
            self._power_remaining = POWER_DURATION
        self.ghost_combo = 0

    def eat_ghost(self) -> int:
        """ add value of consumed ghost"""
        index = min(self.ghost_combo, len(GHOST_POINTS) - 1)
        points = GHOST_POINTS[index]
        self.ghost_combo += 1
        self.add_point(points)
        return points

    def end_power_mode(self) -> None:
        """ state of end power mode"""
        if self.state is PacManState.SUPER:
            self.state = PacManState.NORMAL
        self.ghost_combo = 0

    @property
    def power_remaining(self) -> float:
        """Return the remaining power mode duration."""
        return self._power_remaining

    def update_power_remaining(self, delta_time: float) -> None:
        """Advance the power remaining time and restore normal mode."""
        if (
            self.state is not PacManState.SUPER
            or self._power_remaining <= 0
            or delta_time <= 0
        ):
            return
        self._power_remaining = max(
            0.0, self._power_remaining - delta_time
        )
        if self._power_remaining == 0:
            self.end_power_mode()

    def lose_life(self) -> None:
        """ managing the loss of a life and the death of Pac-Man"""
        self.lives = max(0, self.lives - 1)
        self.ghost_combo = 0
        self.state = PacManState.DEAD
        self._death_recovery_remaining = DEATH_RECOVERY_DURATION

    @property
    def death_recovery_remaining(self) -> float:
        """Return the remaining shared Pac-Man/ghost recovery duration."""
        return self._death_recovery_remaining

    def update_death_recovery(self, delta_time: float) -> None:
        """Advance the shared post-death interval and restore normal mode."""
        if (
            self.state is not PacManState.DEAD
            or self._death_recovery_remaining <= 0
            or delta_time <= 0
        ):
            return
        self._death_recovery_remaining = max(
            0.0, self._death_recovery_remaining - delta_time
        )
        if self._death_recovery_remaining == 0:
            self.state = PacManState.NORMAL

    def next_level(self) -> None:
        """ init the next level"""
        if (self.level - 1) % SPEED_STEP_LEVELS == 0:
            self._speed = self._speed + SPEED_INCREASE
        self.level += 1
        self.ghost_combo = 0
        self.level_time = LEVEL_TIME
        self.state = PacManState.NORMAL
        self._death_recovery_remaining = 0.0

    def is_over(self) -> bool:
        """ init the end of game"""
        return self.lives <= 0

    def cheated(self) -> bool:
        """ Return if the actual Game is cheated or not. """
        return self.__cheat
    def mark_as_cheated(self) -> None:
        """ Mark the current Game as cheated if DebugMode as been activated. """
        self.__cheat = True

    def level_seed(self) -> int:
        """ Return the seed for the actual level generation. """
        if self.level == 1:
            return self._seed
        else:
            self._seed = random.randint(0, 100)
            return self._seed
