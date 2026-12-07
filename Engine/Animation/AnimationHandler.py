from ..Graphics import MlxDisplay
from .Animation import Animation
from ..Sprite import Sprite


class AnimationHandler:
    """
    Animation Handler Class definition

    Animation Handler is the system that will manage multiple Sprite
        and timing to create an animation.
    Every Entity/Game Object/ Scene containing animation must have
        their own AnimationHandler instance.
    """

    def __init__(self, animations: dict[str, Animation]) -> None:
        """Init Method of AnimationHandler.

        Args:
            animations (dict[str, Animation]): Named animations to manage.

        Returns:
            None: This method does not return a value.
        """
        if not animations:
            raise ValueError(
                "an animation handler needs at least one animation"
            )
        self.__animations = dict(animations)
        self.__actual_key = next(iter(self.__animations))
        self.__actual_animation = self.__animations[self.__actual_key]

    def set_animation(self, key: str) -> None:
        """Set the current animation of the Animation Handler.

        Args:
            key (str): Key code to check or process.

        Returns:
            None: This method does not return a value.
        """
        try:
            animation = self.__animations[key]
        except KeyError as error:
            raise KeyError(f"unknown animation key: {key}") from error
        if key != self.__actual_key:
            animation.reset()
        self.__actual_key = key
        self.__actual_animation = animation

    def add_animation(self, key: str, animation: Animation) -> None:
        """ Add an animation in the AnimationHandler dict.

        Args:
            animation (Animation): Animation Object.
            key (str): Key code to refer animation

        Rerturns:
            None: This method does nto return a value.
        """
        if not isinstance(animation, Animation):
            raise ValueError("AnimationHandler: wrong animation Type")
        elif key is None:
            raise ValueError("AnimationHandler: need key to refer animation")
        else:
            self.__animations.update({key: animation})

    def update(self, delta_time: float) -> None:
        """Advance the active animation independently of drawing.

        Args:
            delta_time (float): Elapsed time for this update.

        Returns:
            None: This method does not return a value.
        """
        self.__actual_animation.update(delta_time)

    def last_frame(self) -> bool:
        """ Return boolean if the actual animation is last frame or not. """
        return self.__actual_animation.finished

    @property
    def current_key(self) -> str:
        """Return the active animation's key.

        Returns:
            str: the active animation's key.
        """
        return self.__actual_key

    @property
    def current_frame_index(self) -> int:
        """Return the active animation's current frame index.

        Returns:
            int: the active animation's current frame index.
        """
        return self.__actual_animation.current_index

    @property
    def current_sprite(self) -> Sprite:
        """Return the sprite for the active animation's current frame.

        Returns:
            Sprite: the sprite for the active animation's current frame.
        """
        return self.__actual_animation.current_sprite

    def get_actual_frame(self) -> Sprite:
        """Return the active animation's current frame for rendering.

        Returns:
            Sprite: the active animation's current frame for rendering.
        """
        return self.current_sprite

    def draw(
            self,
            display: MlxDisplay,
            pos: tuple[int, int],
            size: tuple[int, int] | None = None,
    ) -> None:
        """Draw the actual animation on the given display at the given
        position.

        Args:
            display (MlxDisplay): Display to draw on.
            pos (tuple[int, int]): Position to use.
            size (tuple[int, int] | None): Dimensions to use.

        Returns:
            None: This method does not return a value.
        """
        sprite: Sprite = self.current_sprite
        sprite.draw(display, pos, size)
