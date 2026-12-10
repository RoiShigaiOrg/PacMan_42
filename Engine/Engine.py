from .Graphics.MlxDisplay import MlxDisplay
from .FileManager import FileManager
from .FileManager.Loader import Loader
from typing import Any, Tuple, cast
from .Graphics.MlxWindow import MlxWindow
from .Application.Application import Application
from .InputHandler import InputHandler
from .SceneManager.SceneManager import SceneManager
from .Clock import Clock
from .Physics import PhysicsEngine
from .ConfigHandler.ConfigHandler import ConfigHandler
from .FileManager.Loader.SpriteLoader import SpriteLoader
from .Sprite.SpriteSheet import SpriteSheet
from .InputHandler.KeyCode import KEY_C, KEY_CONTROL_LEFT, KEY_CONTROL_RIGHT
from pathlib import Path
from pydantic import BaseModel
import mlx
import signal
import time
from types import FrameType


class Engine:
    """
        Engine Class Definition

        The Engine is the backbone of the whole backend of the project.
        Handle the files operation for map creation,
            score storage and assets/sprites loading.
        Handle the coordonate of the whole Entity present in the project,
            Pathfinding algorithm and position updates

    """

    def __init__(
            self,
            program_name: str,
            config_loader: Loader,
            target_fps: float | None = 60.0,
    ) -> None:
        """Initialize the engine.

        Args:
            program_name (str): Name of the application.
            config_loader (Loader): Loader used to read engine configuration.
            target_fps (float | None): Target frame rate.

        Returns:
            None: This method does not return a value.
        """

        self._session = mlx.Mlx()
        self._mlx_ptr: Any = self._session.mlx_init()
        if not self._mlx_ptr:
            raise RuntimeError("failed to initialize MLX")
        self.__file_manager: FileManager = FileManager()
        self.__config_loader = config_loader
        self.__config: ConfigHandler[BaseModel] = ConfigHandler(
                self.__file_manager.load(
                    config_loader
                )
            )
        self._window = MlxWindow(
                self._session,
                self._mlx_ptr,
                tuple(self.get_config_key("dimension")),
                program_name
                )
        self.fps: float = 0.0
        self.scene_manager = SceneManager()
        self._input_handler = InputHandler(
            self._session,
            self._mlx_ptr,
            self._window.native_ptr,
        )
        self.__physics = PhysicsEngine()
        self._clock = Clock(target_fps=target_fps)

    @property
    def file_manager(self) -> FileManager:
        """Return the file service owned by this engine.

        Returns:
            FileManager: the file service owned by this engine.
        """
        return self.__file_manager

    @property
    def input_handler(self) -> InputHandler:
        """Return the input service owned by this engine.

        Returns:
            InputHandler: the input service owned by this engine.
        """
        return self._input_handler

    @property
    def physics(self) -> PhysicsEngine:
        """Return the physics service owned by this engine.

        Returns:
            PhysicsEngine: the physics service owned by this engine.
        """
        return self.__physics

    def get_config_key(self, key: str) -> Any:
        """Return the value stored in the given key from the config.

        Args:
            key (str): Key code to check or process.

        Returns:
            Any: the value stored in the given key from the config.
        """
        return self.__config[key]

    def set_config_key(self, key: str, value: Any) -> Any:
        """Set the value of a Config key.

        Args:
            key (str): Key code to check or process.
            value (Any): Value to apply or return.

        Returns:
            Any: No value is returned; the configuration key is updated in
                place.
        """
        self.__config[key] = value

    def get_window(self) -> MlxWindow:
        """Return the MlxWindow Object Instance.

        Returns:
            MlxWindow: the MlxWindow Object Instance.
        """
        return self._window

    def create_display(self, size: Tuple[int, int]) -> MlxDisplay:
        """Create a Display from the actual window.

        Args:
            size (Tuple[int, int]): Dimensions to use.

        Returns:
            MlxDisplay: Created a Display from the actual window.
        """
        return self._window.create_display(
                    size
                )

    def apply_resolution(self, size: tuple[int, int]) -> None:
        """Replace the window and refresh scenes for an allowed resolution.

        Args:
            size (tuple[int, int]): Dimensions to use.

        Returns:
            None: This method does not return a value.
        """
        available = self.get_config_key("available_dimension")
        if not isinstance(available, dict):
            raise ValueError("available resolutions must be a mapping")
        allowed_sizes = {
            tuple(dimension)
            for dimension in available.values()
            if isinstance(dimension, (list, tuple))
        }
        if size not in allowed_sizes:
            raise ValueError(f"unsupported resolution: {size}")
        if size == self._window.size():
            self.scene_manager.resolution_changed()
            return

        self._window.recreate(size, self._input_handler.attach_window)
        self.set_config_key("dimension", size)
        self.scene_manager.resolution_changed()

    def load_sprite_sheet(
            self,
            image_path: Path,
            metadata_path: Path | None = None,
    ) -> SpriteSheet:
        """Load a sprite sheet using this engine's active MLX session.

        Args:
            image_path (Path): Path to the image file.
            metadata_path (Path | None): Path to the metadata file.

        Returns:
            SpriteSheet: Loaded a sprite sheet using this engine's active MLX
                session.
        """
        loader = SpriteLoader(
            image_path,
            self._session,
            self._mlx_ptr,
            metadata_path,
        )
        return cast(SpriteSheet, self.__file_manager.load(loader))

    def run(self, application: Application) -> None:
        """Run the application until the MLX loop exits.

        Args:
            application (Application): Application to run.

        Returns:
            None: This method does not return a value.
        """
        fps_frames = 0
        fps_started = time.perf_counter()
        shutdown_requested = False

        def request_shutdown(
                _signal_number: int, _frame: FrameType | None
        ) -> None:
            """Request a clean exit from the MLX loop."""
            nonlocal shutdown_requested
            shutdown_requested = True

        def frame(_param: object) -> None:
            """Update and render one application frame."""
            nonlocal fps_frames, fps_started
            ctrl_c_pressed = (
                self._input_handler.was_key_pressed(KEY_C)
                and (
                    self._input_handler.is_key_down(KEY_CONTROL_LEFT)
                    or self._input_handler.is_key_down(KEY_CONTROL_RIGHT)
                )
            )
            if shutdown_requested or ctrl_c_pressed:
                self._session.mlx_loop_exit(self._mlx_ptr)
                return
            delta_time = self._clock.tick()
            if shutdown_requested:
                self._session.mlx_loop_exit(self._mlx_ptr)
                return
            application.update(delta_time, self._input_handler)
            application.render()
            fps_frames += 1
            now = time.perf_counter()
            elapsed = now - fps_started
            if elapsed >= 1.0:
                self.fps = fps_frames / elapsed
                fps_frames = 0
                fps_started = now
            self._input_handler.end_frame()

        shutdown_signals = [signal.SIGINT, signal.SIGTERM]
        sighup = getattr(signal, "SIGHUP", None)
        if sighup is not None:
            shutdown_signals.append(sighup)
        previous_handlers: dict[signal.Signals, Any] = {}
        try:
            for shutdown_signal in shutdown_signals:
                previous_handlers[shutdown_signal] = signal.getsignal(
                    shutdown_signal
                )
                signal.signal(shutdown_signal, request_shutdown)
            self._input_handler.register_hooks()
            self._session.mlx_loop_hook(
                    self._mlx_ptr,
                    frame,
                    None
                    )
            self._session.mlx_loop(self._mlx_ptr)
        finally:
            try:
                self.__file_manager.store(self.__config_loader)
                self._window.close()
                self._session.mlx_release(self._mlx_ptr)
            finally:
                for (
                    shutdown_signal,
                    previous_handler,
                ) in previous_handlers.items():
                    signal.signal(shutdown_signal, previous_handler)
