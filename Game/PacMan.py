from Engine.Engine import Engine
from Engine.Application import Application
from Engine.InputHandler import InputHandler
from .Scenes.MainScene import MainScene
from .Scenes.MapScene import MapScene
from .Scenes.OptionScene import OptionScene
from .Scenes.EndLevelScene import EndLevel
from .Scenes.ModeScene import ModeScene
from Engine.Graphics.MlxDisplay import MlxDisplay
from typing import Tuple
from pathlib import Path
from .Scenes.GameOverScene import GameOverScene
from .GameState.GameStateFactory import GameStateFactory
from .Scenes.ScoreScene import ScoreScene
from .Loader import GameConfigLoader
from .Scenes.CheatScene import CheatScene
from .Scenes.InstructionScene import InstructionScene


class PacMan(Application):
    """
        Main Class of the Project.

        This PacMac Class will compose with all different features
            from Engine to run the Game.
    """

    def __init__(self, config_file: Path) -> None:
        """Init Method of the PacMan.

        Args:
            config_file (Path): Path to the configuration file.

        Returns:
            None: This method does not return a value.
        """
        self.engine: Engine = Engine("Pac-Man", GameConfigLoader(config_file))
        self.game: GameStateFactory = GameStateFactory(self.engine)
        self.color: str
        self.dimension: Tuple[int, int] = self.engine.get_config_key(
            "dimension"
        )
        self.display: MlxDisplay
        game_scene = MapScene(
            self.engine,
            self.engine.create_display(self.dimension),
            self.game,
        )
        self.engine.scene_manager.add_scene(
            {
                "main_scene": MainScene(
                    self.engine,
                    self.engine.create_display(self.dimension),
                    game_scene.start_new_game,
                ),
                "game_scene": game_scene,
                "game_over_scene": GameOverScene(
                    self.engine,
                    self.engine.create_display(self.dimension),
                    self.game,
                    "game  over"
                ),
                "score_scene": ScoreScene(
                    self.engine,
                    self.engine.create_display(self.dimension),
                    self.game,
                    False
                ),
                "leaderboard_scene": ScoreScene(
                    self.engine,
                    self.engine.create_display(self.dimension),
                    self.game,
                    True
                ),
                "endlevel_scene": EndLevel(
                    self.engine,
                    self.engine.create_display(self.dimension),
                    self.game,
                ),
                "option_scene": OptionScene(
                    self.engine,
                    self.engine.create_display(self.dimension),
                ),
                "mode_scene": ModeScene(
                    self.engine,
                    self.engine.create_display(self.dimension),
                    self.game,
                ),
                "cheat_scene": CheatScene(
                    self.engine,
                    self.engine.create_display(self.dimension),
                    self.game,
                ),
                "instruction_scene": InstructionScene(
                    self.engine,
                    self.engine.create_display(self.dimension),
                ),
                "victory_scene": GameOverScene(
                    self.engine,
                    self.engine.create_display(self.dimension),
                    self.game,
                    "victory"
                )
            }

        )

    def update(
            self, delta_time: float, input_handler: InputHandler
    ) -> None:
        """Update Method of the PacMan Class.

        Args:
            delta_time (float): Elapsed time for this update.
            input_handler (InputHandler): Input handler to read input from.

        Returns:
            None: This method does not return a value.
        """
        self.engine.scene_manager.update(delta_time, input_handler)

    def render(self) -> None:
        """Render the actual scene in the SceneManager.

        Returns:
            None: This method does not return a value.
        """
        self.engine.scene_manager.render()

    def run(self) -> None:
        """Main method that will contain the loop of the program.

        Returns:
            None: This method does not return a value.
        """
        self.engine.scene_manager.change_scene("main_scene")
        self.engine.run(self)
