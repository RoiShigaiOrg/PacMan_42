from typing import Dict

from .Scene.Scene import Scene
from ..InputHandler import InputHandler


class SceneManager:
    """
        ScreenManager Object Class Definition

        The ScreenManger is one of the main component for Graphical
            Engine. It will manage the different screen/menu and give it
            to the mlx_screen object.
    """

    def __init__(
            self,
            screen_dict: Dict[str, Scene] | None = None) -> None:
        """ Init Method of the ScreenManager Object """
        self.__screens: Dict[str, Scene] = dict(screen_dict or {})
        self.__actual_screen: Scene | None = None
        self.__last: Scene | None = None
        if self.__screens:
            self.__actual_screen = next(iter(self.__screens.values()))

    @property
    def actual_screen(self) -> Scene | None:
        """Return the currently selected screen, if one is registered."""
        return self.__actual_screen

    def change_scene(self, scene_id: str) -> None:
        """ Change to the given screen_id to render in the mlx window """
        print(f"scene_id: {scene_id}")
        if scene_id in self.__screens:
            next_screen = self.__screens[scene_id]
            if next_screen is self.__actual_screen:
                return
            if self.__actual_screen is not None:
                self.__actual_screen.on_exit()
            self.__last = self.__actual_screen
            self.__actual_screen = next_screen
            self.__actual_screen.render_on_change()
        else:
            raise ValueError(f"ScreenManager Error: {scene_id} do not exist")

    def add_scene(self, scene: Dict[str, Scene]) -> None:
        """Register a screen under ``screen_id``."""
        self.__screens.update(scene)

    def last_scene(self) -> None:
        """ Set the SceneManager to the last scene. """
        if self.__last is None or self.__actual_screen is None:
            raise ValueError("SceneManager: No Last Scene available")

        current = self.__actual_screen
        current.on_exit()
        self.__actual_screen = self.__last
        self.__last = current
        self.__actual_screen.render_on_change()

    def render(self) -> None:
        """Render and present the currently selected screen."""
        if self.__actual_screen is None:
            raise RuntimeError("ScreenManager has no active screen")

        self.__actual_screen.render()

    def resolution_changed(self) -> None:
        """Notify registered scenes and redraw the active one."""
        print("scene manager: apply resolution")
        for scene in dict.fromkeys(self.__screens.values()):
            scene.on_resolution_changed()
        if self.__actual_screen is not None:
            self.__actual_screen.render_on_change()

    def update(
            self,
            delta_time: float,
            input_handler: InputHandler | None = None,
    ) -> None:
        if self.__actual_screen is None:
            raise RuntimeError("ScreenManager has no active screen")

        if input_handler is not None:
            self.__actual_screen.update(delta_time, input_handler)
