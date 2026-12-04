from Engine.SceneManager import Scene
from Engine.Engine import Engine
from Engine.Graphics import MlxDisplay
from Engine.InputHandler import InputHandler
from Engine.InputHandler.KeyCode import KEY_ESC

WHITE = 0xFFFFFFFF
CHAR_WIDTH = 10
CONTROL_POSITIONS = (0.1, 0.2)
DEBUG_POSITIONS = (0.32, 0.4, 0.48)
RULE_POSITIONS = (0.6, 0.66, 0.72, 0.78)
DEBUG_ROWS = (
    "F1: Open cheats     F2: Reset map",
    "F3: Kill ghosts      F4: Toggle Super",
    "F5: End level        ESC: Return",
)
GAME_RULES = (
    "Eat all Pellet to complete the level",
    "Special pellet make you invicible",
    "Eating Ghost gives you extra points",
    "Every 10000 points you gain special bonus !!",
)


class InstructionScene(Scene):
    """Display the controls and rules for the game."""

    def __init__(self, engine: Engine, display: MlxDisplay) -> None:
        """Initialize the InstructionScene.

        Args:
            engine (Engine): Engine providing the required services.
            display (MlxDisplay): Display to draw on.

        Returns:
            None: This method does not return a value.
        """
        super().__init__()
        self.__engine = engine
        self.__display = display
        self.__control_rows = (
            f"UP: {self.__key_character('UP')}       "
            f"DOWN: {self.__key_character('DOWN')}",
            f"LEFT: {self.__key_character('LEFT')}       "
            f"RIGHT: {self.__key_character('RIGHT')}",
        )
        self.__text_rows: tuple[tuple[str, float], ...] = (
            *zip(self.__control_rows, CONTROL_POSITIONS),
            *zip(DEBUG_ROWS, DEBUG_POSITIONS),
            *zip(GAME_RULES, RULE_POSITIONS),
        )
        self.__next_row = 0

    def render_on_change(self) -> None:
        """Reset the text draw and clear the previous scene.

        Returns:
            None: This method does not return a value.
        """
        self.__control_rows = (
            f"UP: {self.__key_character('UP')}       "
            f"DOWN: {self.__key_character('DOWN')}",
            f"LEFT: {self.__key_character('LEFT')}       "
            f"RIGHT: {self.__key_character('RIGHT')}",
        )
        self.__text_rows = (
            *zip(self.__control_rows, CONTROL_POSITIONS),
            *zip(DEBUG_ROWS, DEBUG_POSITIONS),
            *zip(GAME_RULES, RULE_POSITIONS),
        )
        self.__display.clear_window()
        self.__display.clear(0xFF000000)
        self.__display.render()
        self.__next_row = 0

    def render(self) -> None:
        """Draw one row per frame to stay within MLX's draw batch limit.

        Returns:
            None: This method does not return a value.
        """
        if self.__next_row >= len(self.__text_rows):
            return
        text, y = self.__text_rows[self.__next_row]
        self.__write_centered(text, y)
        self.__next_row += 1

    def update(
            self, _delta_time: float, input_handler: InputHandler
    ) -> None:
        """Return to the main menu when Escape is pressed.

        Args:
            _delta_time (float): Elapsed time for this update.
            input_handler (InputHandler): Input handler to read input from.

        Returns:
            None: This method does not return a value.
        """
        if input_handler.was_key_pressed(KEY_ESC):
            self.__engine.scene_manager.change_scene("main_scene")

    def __write_centered(self, text: str, y: float) -> None:
        """Draw one centered line using the MLX font width."""
        x = (self.__display.width - len(text) * CHAR_WIDTH) // 2
        self.__display.write_text(
            x, self.__display.relative_height(y), WHITE, text)

    def __key_character(self, key: str) -> str:
        """Show printable configured key codes as readable characters."""
        code = self.__engine.get_config_key(key)
        if isinstance(code, int) and 32 <= code <= 126:
            return chr(code).upper()
        return str(code)
