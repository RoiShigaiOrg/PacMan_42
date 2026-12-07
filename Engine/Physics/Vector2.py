from __future__ import annotations

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class Vector2:
    """Represent a two-dimensional point or vector.

    Attributes:
        x: The horizontal component.
        y: The vertical component.
    """

    x: float
    y: float

    def __add__(self, other: Vector2) -> Vector2:
        """Return the component-wise sum of two vectors.

        Args:
            other (Vector2): Vector to combine with this one.

        Returns:
            Vector2: the component-wise sum of two vectors.
        """
        return Vector2(self.x + other.x, self.y + other.y)

    def __sub__(self, other: Vector2) -> Vector2:
        """Return the component-wise difference of two vectors.

        Args:
            other (Vector2): Vector to combine with this one.

        Returns:
            Vector2: the component-wise difference of two vectors.
        """
        return Vector2(self.x - other.x, self.y - other.y)

    def __mul__(self, scalar: float) -> Vector2:
        """Return this vector multiplied by a scalar.

        Args:
            scalar (float): Multiplier applied to both vector components.

        Returns:
            Vector2: this vector multiplied by a scalar.
        """
        return Vector2(self.x * scalar, self.y * scalar)

    def length_squared(self) -> float:
        """Return the squared Euclidean length of this vector.

        Returns:
            float: the squared Euclidean length of this vector.
        """
        return self.x * self.x + self.y * self.y

    def length(self) -> float:
        """Return the Euclidean length of this vector.

        Returns:
            float: the Euclidean length of this vector.
        """
        return math.sqrt(self.length_squared())

    def normalized(self) -> Vector2:
        """Return a unit-length copy of this vector.

        Returns:
            Vector2: a unit-length copy of this vector.
        """
        length = self.length()
        if length == 0:
            raise ValueError("Cannot normalize a zero-length vector")
        return Vector2(self.x / length, self.y / length)
