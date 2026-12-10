from Engine import Scene
from Engine.Engine import Engine
from Engine.Graphics.MlxDisplay import MlxDisplay
from Engine.InputHandler import InputHandler
from Engine.InputHandler.KeyCode import KEY_ESC
from Game.GameState.GameStateFactory import GameStateFactory
from Game.GameState.GameState import MAX_LIVES
from ..UI.XpmAlphabet import XpmAlphabet


BLACK: int = 0xFF000000
WHITE: int = 0xFFFFFFFF
GREY: int = 0xFF9A9A9A
FILE_ALPHABET: str = "assets/alphabet"
TITLE_POSITION: float = 0.1
TITLE: str = "Cheats"
SCORE_STEP: int = 1000
SPEED_STEP: float = 0.1
MIN_SPEED: float = 0.1
CHEAT_COUNT: int = 4


class CheatScene(Scene):
    """Edit values on the active run without changing engine config."""

    def __init__(
            self,
            engine: Engine,
            display: MlxDisplay,
            game: GameStateFactory,
    ) -> None:
        """Initialize the CheatScene.

        Args:
            engine (Engine): Engine providing the required services.
            display (MlxDisplay): Display to draw on.
            game (GameStateFactory): Game state factory for this scene.

        Returns:
            None: This method does not return a value.
        """
        super().__init__()
        self.__title_font: XpmAlphabet = XpmAlphabet(FILE_ALPHABET)
        self.__engine = engine
        self.__display = display
        self.__game = game
        self.__selection = 0

    def update(
            self,
            delta_time: float,
            input_handler: InputHandler,
    ) -> None:
        """Select a stat, adjust it, or return to the running game.

        Args:
            delta_time (float): Elapsed time for this update.
            input_handler (InputHandler): Input handler to read input from.

        Returns:
            None: This method does not return a value.
        """
        if input_handler.was_key_pressed(KEY_ESC):
            self.__engine.scene_manager.change_scene("game_scene")
            return

        if input_handler.was_key_pressed(
                self.__engine.get_config_key("UP")):
            self.__selection = (self.__selection - 1) % CHEAT_COUNT
            return
        if input_handler.was_key_pressed(
                self.__engine.get_config_key("DOWN")):
            self.__selection = (self.__selection + 1) % CHEAT_COUNT
            return

        if input_handler.was_key_pressed(
                self.__engine.get_config_key("LEFT")):
            self.__adjust(-1)
        elif input_handler.was_key_pressed(
                self.__engine.get_config_key("RIGHT")):
            self.__adjust(1)

    def render_on_change(self) -> None:
        """Draw the cheat menu when it becomes the active scene.

        Returns:
            None: This method does not return a value.
        """
        self.__display.clear_window()
        self.__display.clear(BLACK)
        self.__render_title()
        self.__static_layer = self.__display.snapshot()
        self.mark_full_screen_dirty(self.__display)
        self.__draw()

    def render(self) -> None:
        """Redraw the small menu so changed values are immediately visible.

        Returns:
            None: This method does not return a value.
        """
        self.__draw()

    def __render_title(self) -> None:
        """Draw the XPM title, centered, in the static layer."""
        width = self.__title_font.length_texte(TITLE)
        self.__title_font.write(
            self.__display,
            (self.__display.width - width) // 2,
            self.__display.relative_height(TITLE_POSITION),
            TITLE,
        )

    def on_resolution_changed(self) -> None:
        """The next render uses the display's current dimensions.

        Returns:
            None: This method does not return a value.
        """

    def __adjust(self, step: int) -> None:
        """Adjust the selected cheat value."""
        state = self.__game.state
        if self.__selection == 0:
            state.lives = min(MAX_LIVES, max(0, state.lives + step))
        elif self.__selection == 1:
            state.scores = max(0, state.scores + step * SCORE_STEP)
        elif self.__selection == 2:
            state.speed = max(
                MIN_SPEED,
                state.speed + step * SPEED_STEP,
            )
        else:
            state.invulnerable = not state.invulnerable
        state.mark_as_cheated()

    def __draw(self) -> None:
        """Draw the cheat-entry interface."""
        state = self.__game.state
        self.__display.clear(BLACK)
        self.__render_title()
        self.__display.render()

        x = self.__display.relative_width(0.25)
        y = self.__display.relative_height(0.3)
        line_height = max(24, self.__display.relative_height(0.06))
        self.__display.write_text(x, y, WHITE, "DEBUG CHEATS")
        rows = (
            f"Lives: {state.lives}",
            f"Score: {state.scores}",
            f"Speed: {state.speed:.1f}x",
            f"Invulnerable: {'ON' if state.invulnerable else 'OFF'}",
        )
        for index, text in enumerate(rows):
            marker = "> " if index == self.__selection else "  "
            self.__display.write_text(
                x,
                y + (index + 1) * line_height,
                WHITE,
                marker + text,
            )
        self.__display.write_text(
            x,
            y + 5 * line_height,
            GREY,
            "UP/DOWN: SELECT  LEFT/RIGHT: CHANGE  ESC: RETURN",
        )
