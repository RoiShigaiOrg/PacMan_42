from .Collision import Collision
from .CollisionDetection import detect_collision
from .Collider import Collider
from .Vector2 import Vector2


class PhysicsEngine:
    """
        Physic Engine Class Definition

        The PhysicsEngine is the part of the Engine that will
            compute all the mouvement velocity and checks for the
            Collision between multiple objects.
    """

    def handle_collision(
            self, first: Collider, second: Collider
    ) -> Collision | None:
        """Detect overlap between two physics colliders.

        Args:
            first (Collider): First collider to test.
            second (Collider): Second collider to test.

        Returns:
            Collision | None: Detected overlap between two physics colliders.
        """
        return detect_collision(first, second)

    def can_move(
            self, collider: Collider, delta: Vector2, *others: Collider
    ) -> bool:
        """Check whether a collider could move by a delta without colliding.

        Args:
            collider (Collider): Collider to update or inspect.
            delta (Vector2): Movement offset to apply.
            *others (Collider): Other colliders that may block movement.

        Returns:
            bool: Whether move.
        """
        original = collider.position
        try:
            collider.position = original + delta
            blocked = any(
                detect_collision(collider, other) is not None
                for other in others
            )
        finally:
            collider.position = original
        return not blocked
