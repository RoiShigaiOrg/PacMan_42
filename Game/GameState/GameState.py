from abc import ABC, abstractmethod
from enum import Enum
from pathlib import Path
from typing import ClassVar
from Engine.Engine import Engine
import random

BONUS_LIFE_POINT: int = 2000
EXTRA_LIFE_SCORE: int = 10000
LEVEL_TIME: float = 120.0
GHOST_EAT_SLOW_DURATION: float = 0.2
GHOST_EAT_SLOW_FACTOR: float = 0.2
MAX_LIVES: int = 4


class PacManState(Enum):
    NORMAL = 1
    SUPER = 2
    DEAD = 3


class GameMode(Enum):
    """How the game is played."""

    ARCADE = "arcade"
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

    def __init__(self,  engine: Engine) -> None:
        """Init class variables.

        Args:
            engine (Engine): Engine providing the required services.

        Returns:
            None: This method does not return a value.
        """
        self.running: bool = True
        self._seed: int = 56
        self.engine = engine
        self.__start_lives = engine.get_config_key("lives")
        self.__extra_life_milestone: int = self.engine.get_config_key(
                "extra_life"
            )
        self.reset_stats()

    @property
    @abstractmethod
    def mode(self) -> GameMode:
        """The game mode of this class.

        Returns:
            GameMode: The game mode represented by this state.
        """

    @abstractmethod
    def has_won(self) -> bool:
        """True when the game is won (never in some modes).

        Returns:
            bool: Whether won.
        """

    @property
    def score_file(self) -> Path:
        """The leaderboard file of this mode.

        Returns:
            Path: Path to this mode's leaderboard file.
        """
        return self.SCORE_FILE

    def reset_stats(self) -> None:
        """Initialize variables for the start of a game/level.

        Returns:
            None: This method does not return a value.
        """
        self.__cheat: bool = False
        self.invulnerable: bool = False
        self.lives: int = self.__start_lives
        self._speed: float = 1.0
        self._normal_speed: float = 1.0
        self.speed = 1.0
        self.level_time: float = self.engine.get_config_key("level_time")
        self.scores: int = 0
        self.level: int = 1
        self.ghost_combo: int = 0
        self.__extra_life_milestone = self.engine.get_config_key(
                "extra_life"
            )
        self.extra_life_given: bool = False
        self.state: PacManState = PacManState.NORMAL
        self._death_recovery_remaining: float = 0.0
        self._ghost_eat_slow_remaining: float = 0.0
        self.play_time: float = 0.0
        self.level_play_time: float = 0.0
        self._power_remaining: float = 0.0
        self.perfect: bool = False
        self.max_level = self.engine.get_config_key(
                "max_level"
            )

    @property
    def speed(self) -> float:
        """Return the current movement speed.

        Returns:
            float: the current movement speed.
        """
        return self._speed

    @speed.setter
    def speed(self, value: float) -> None:
        """Set movement speed, capped at the configured maximum.

        Args:
            value (float): Value to apply or return.

        Returns:
            None: This method does not return a value.
        """
        if value <= 0:
            raise ValueError(f"speed must be positive, not {value}")
        self._speed = min(value, self.engine.get_config_key("max_speed"))

    @property
    def movement_speed(self) -> float:
        """Return the normal speed with any active hit-feedback slowdown.

        Returns:
            float: the normal speed with any active hit-feedback slowdown.
        """
        if self._ghost_eat_slow_remaining > 0:
            return self.speed * GHOST_EAT_SLOW_FACTOR
        return self.speed

    def update_ghost_eat_slow(self, delta_time: float) -> None:
        """Advance the short slowdown triggered by eating a ghost.

        Args:
            delta_time (float): Elapsed time for this update.

        Returns:
            None: This method does not return a value.
        """
        if delta_time > 0:
            self._ghost_eat_slow_remaining = max(
                0.0, self._ghost_eat_slow_remaining - delta_time
            )

    def time_in_level(self, delta_time: float) -> None:
        """Call once per frame: the time left goes down to 0.

        Args:
            delta_time (float): Elapsed time for this update.

        Returns:
            None: This method does not return a value.
        """
        self.play_time += delta_time
        self.level_play_time += delta_time
        if self.level_time <= 0:
            return
        self.level_time = max(0.0, self.level_time - delta_time)

    def add_point(self, points: int) -> None:
        """Increases the score.

        Args:
            points (int): Points to add to the score.

        Returns:
            None: This method does not return a value.
        """
        old_score = self.scores
        self.scores += points
        interval = int(self.engine.get_config_key("extra_life"))

        milestones_crossed = max(
            0,
            self.scores // interval - old_score // interval,
        )

        for _ in range(milestones_crossed):
            if self.lives < MAX_LIVES:
                self.lives += 1
            else:
                self.scores += BONUS_LIFE_POINT

    def eat_pac_dot(self) -> None:
        """Add value point of pellet.

        Returns:
            None: This method does not return a value.
        """
        self.add_point(self.engine.get_config_key("pacgum_points"))

    def eat_fruit(self) -> None:
        """Add value point of power by pellet.

        Returns:
            None: This method does not return a value.
        """
        self.add_point(self.engine.get_config_key("super_points"))
        if self.state is not PacManState.DEAD:
            self.state = PacManState.SUPER
            self._power_remaining = self.engine.get_config_key(
                "power_duration")
        self.ghost_combo = 0

    def eat_ghost(self) -> int:
        """Add value of consumed ghost: doubled for each ghost in a row.

        Returns:
            int: Points awarded for eating the ghost.
        """
        self._ghost_eat_slow_remaining = GHOST_EAT_SLOW_DURATION
        base = int(self.engine.get_config_key("ghost_points"))
        combo = min(self.ghost_combo, int(self.engine.get_config_key(
            "max_ghost_combo")))
        points = base * 2 ** combo
        self.ghost_combo += 1
        self.add_point(points)
        return int(points)

    def end_power_mode(self) -> None:
        """State of end power mode.

        Returns:
            None: This method does not return a value.
        """
        if self.state is PacManState.SUPER:
            self.state = PacManState.NORMAL
        self.ghost_combo = 0

    @property
    def power_remaining(self) -> float:
        """Return the remaining power mode duration.

        Returns:
            float: the remaining power mode duration.
        """
        return self._power_remaining

    def update_power_remaining(self, delta_time: float) -> None:
        """Advance the power remaining time and restore normal mode.

        Args:
            delta_time (float): Elapsed time for this update.

        Returns:
            None: This method does not return a value.
        """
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
        """Managing the loss of a life and the death of Pac-Man.

        Returns:
            None: This method does not return a value.
        """
        self.lives = max(0, self.lives - 1)
        if self.extra_life_given:
            self.extra_life_given = False
        self.ghost_combo = 0
        self.state = PacManState.DEAD
        self._death_recovery_remaining = self.engine.get_config_key(
            "death_recovery_duration")

    @property
    def death_recovery_remaining(self) -> float:
        """Return the remaining shared Pac-Man/ghost recovery duration.

        Returns:
            float: the remaining shared Pac-Man/ghost recovery duration.
        """
        return self._death_recovery_remaining

    def update_death_recovery(self, delta_time: float) -> None:
        """Advance the shared post-death interval and restore normal mode.

        Args:
            delta_time (float): Elapsed time for this update.

        Returns:
            None: This method does not return a value.
        """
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
        """Init the next level.

        Returns:
            None: This method does not return a value.
        """
        step_level = self.engine.get_config_key("step_level")
        if (self.level - 1) % step_level == 0:
            increase = self.engine.get_config_key("speed_increase")
            max_speed = self.engine.get_config_key("max_speed")
            self._normal_speed = min(
                self._normal_speed + increase,
                max_speed,
            )
            self.speed = self.speed + increase
        self.level += 1
        self.ghost_combo = 0
        self.level_time = LEVEL_TIME
        self.level_play_time = 0.0
        self.state = PacManState.NORMAL
        self._death_recovery_remaining = 0.0

    def is_over(self) -> bool:
        """Init the end of game.

        Returns:
            bool: Whether over.
        """
        return self.lives <= 0

    def cheated(self) -> bool:
        """Return if the actual Game is cheated or not.

        Returns:
            bool: Whether the operation succeeded.
        """
        return self.__cheat

    def mark_as_cheated(self) -> None:
        """Mark the current run as cheated.

        Returns:
            None: This method does not return a value.
        """
        self.__cheat = True

    def reset_cheats(self) -> None:
        """Restore cheat-adjusted movement and invulnerability values."""
        self.speed = self._normal_speed
        self.invulnerable = False

    def level_seed(self) -> int:
        """Return the seed for the actual level generation.

        Returns:
            int: the seed for the actual level generation.
        """
        if self.level == 1:
            return self._seed
        else:
            self._seed = random.randint(0, 100)
            return self._seed
