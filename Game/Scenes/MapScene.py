from Engine import Scene
from Engine.Engine import Engine
from Engine.Graphics.MlxDisplay import MlxDisplay
from Engine.InputHandler import InputHandler
from ..GameState import PacManState, GameMode
from Engine.InputHandler.KeyCode import (
        KEY_ESC, KEY_F1, KEY_F2, KEY_F3, KEY_F4, KEY_F5
    )
from ..MapGeneration.MapGeneration import Map
from ..MapGeneration import (
        RELATIVE_MAP_POS_X,
        RELATIVE_MAP_POS_Y,
        RELATIVE_MAP_WIDTH,
        RELATIVE_MAP_HEIGHT
        )
from ..Player.Player import Player
from ..Ghosts.Ghost import FLEA_ROAM_RADIUS, Ghost
from ..Ghosts.Behaviours import Behaviour, TargetPlan
from ..Ghosts.Blinky import Blinky
from ..Ghosts.Clyde import Clyde
from ..Ghosts.Inky import Inky
from ..Ghosts.Pinky import Pinky
from typing import Dict, List, Tuple
from ..UI.Lives import Lives
from ..UI.Score import Score
from ..UI.PowerTime import PowerTimer
from ..UI.Pannel import Pannel
from ..UI.TextPannel import TextPannel
from ..UI import Component
from ..UI.TimerComponent import PlayTimer
from ..UI.LevelDisplay import LevelDisplay
from ..GameState.GameStateFactory import GameStateFactory

DEBUG_PANNEL_X: float = 0.765
DEBUG_PANNEL_Y: float = 0.2
PANNEL_COLOR1: Tuple[int, int] = (0xFF0A0A0A, 0xFF000000)
PANNEL_COLOR2: Tuple[int, int] = (0xFF000000, 0xFF0A0A0A)
PAUSE_MENU_POSITION: Tuple[float, float] = (0.4, 0.3)
PAUSE_MENU_SIZE: Tuple[float, float] = (0.2, 0.3)
BLINK_INTERVAL: float = 0.2
SUPER_BLINK_WARNING: float = 2.0


class MapScene(Scene):
    """A class for drawing the map based on the Map object:
      handling the size of corridors, walls, corners, colors, etc."""

    def __init__(
            self, engine: Engine,
            display: MlxDisplay,
            game: GameStateFactory) -> None:
        """Initialize the MapScene.

        Args:
            engine (Engine): Engine providing the required services.
            display (MlxDisplay): Display to draw on.
            game (GameStateFactory): Game state factory for this scene.

        Returns:
            None: This method does not return a value.
        """
        super().__init__()
        self.__engine = engine
        self.game = game
        self.display = display
        self.__blink_elapsed = 0.0
        self.map = Map(engine, self.game.state.level_seed())
        self.display.clear(0xFF000000)
        self.__configure_map_layout()
        self.map.draw(display)
        self.__player: Player = Player(engine)
        self.__player.InitPlayer(display, self.map)
        self.__ghosts: Dict[str, Ghost] = self.__create_ghosts()
        self.__ghost_targets: dict[
            Ghost, tuple[Behaviour, TargetPlan]
        ] = {}
        for ghost in self.__ghosts.values():
            ghost.init_ghost(display, self.map)

        territories = self.map.graph_territories(
            {
                name: ghost.origin
                for name, ghost in self.__ghosts.items()
            },
            FLEA_ROAM_RADIUS,
        )
        for name, ghost in self.__ghosts.items():
            ghost.set_roam_territory(territories[name])

        for ghost in self.__ghosts.values():
            ghost_cell = self.map.cell_coordinates_at(
                ghost.collider.world_position
            )
            target_plan = ghost.compute_target(
                ghost.behaviour_context(
                    self.__player, self.map, self.game.state, self.__ghosts
                )
            )
            self.__ghost_targets[ghost] = (
                ghost.behaviour, target_plan
            )
            ghost.compute_path(
                ghost_cell,
                target_plan.target,
                self.map.graph,
                target_plan.allowed_cells,
                target_plan.pathfinding,
            )
        self.__physics = engine.physics
        self.mark_full_screen_dirty(display)
        self.__consume_player_pellet()
        debug_pannel_list: List[Component] = [
                TextPannel(0.2, 0.075, PANNEL_COLOR2),
                TextPannel(0.2, 0.075, PANNEL_COLOR1),
                TextPannel(0.2, 0.075, PANNEL_COLOR2),
                TextPannel(0.2, 0.075, PANNEL_COLOR1),
                TextPannel(0.2, 0.075, PANNEL_COLOR2),
            ]
        pause_pannel_list: List[Component] = [
                TextPannel(0.2, 0.1, PANNEL_COLOR1, self.__toggle_pause),
                TextPannel(0.2, 0.1, PANNEL_COLOR1, self.__config_scene),
                TextPannel(0.2, 0.1, PANNEL_COLOR1, self.__exit),
            ]
        self.__debug_pannel: Pannel = Pannel(
                engine,
                0.2, 0.35,
                debug_pannel_list
            )
        self.__pause_menu: Pannel = Pannel(
                engine,
                *PAUSE_MENU_SIZE,
                pause_pannel_list,
                self.__toggle_pause,
            )
        self.__pause_menu.reset_selection()
        for component, label in zip(
                self.__pause_menu.components,
                ("RESUME", "SETTINGS", "QUIT TO MAIN MENU"),
        ):
            component.add_label(label)
        self.__debug_pannel.components[4].add_label("F1: CHEATS")
        if self.__engine.get_config_key("debug"):
            self.__debug_pannel.render(
                    self.display,
                    (self.display.relative_width(DEBUG_PANNEL_X),
                     self.display.relative_height(DEBUG_PANNEL_Y))
                )
        self.__static_layer = self.display.snapshot()
        self.lives = Lives(10, 10, max_lives=4, scale=2)
        self.score = Score(self.display.relative_width(0.6), 10, 0xFFFFFFFF)
        self.power_timer = PowerTimer(self.display.relative_width(0.35), 10)
        self.play_timer = PlayTimer(self.display.relative_width(0.2), 10)
        self.level_display = LevelDisplay(
                self.display.relative_width(0.90),
                10
            )

    def reset_map(self) -> None:
        """Generate a New map and Reset the entity position.

        Returns:
            None: This method does not return a value.
        """
        self.__blink_elapsed = 0.0
        self.map = Map(self.__engine, self.game.state.level_seed())
        self.display.clear(0xFF000000)
        self.__configure_map_layout()
        self.map.draw(self.display)
        if self.__engine.get_config_key("debug"):
            self.__debug_pannel.render(
                    self.display,
                    (self.display.relative_width(DEBUG_PANNEL_X),
                     self.display.relative_height(DEBUG_PANNEL_Y))
                )
        self.__player = Player(self.__engine)
        self.__player.InitPlayer(self.display, self.map)
        self.__ghost_targets.clear()
        for ghost in self.__ghosts.values():
            ghost.init_ghost(self.display, self.map)
            ghost.change_behaviour(Behaviour.CHASE)
            ghost.blink_visible = True

        territories = self.map.graph_territories(
            {
                name: ghost.origin
                for name, ghost in self.__ghosts.items()
            },
            FLEA_ROAM_RADIUS,
        )
        for name, ghost in self.__ghosts.items():
            ghost.set_roam_territory(territories[name])

        for ghost in self.__ghosts.values():
            ghost_cell = self.map.cell_coordinates_at(
                ghost.collider.world_position
            )
            target_plan = ghost.compute_target(
                ghost.behaviour_context(
                    self.__player, self.map, self.game.state, self.__ghosts
                )
            )
            self.__ghost_targets[ghost] = (
                ghost.behaviour, target_plan
            )
            ghost.compute_path(
                ghost_cell,
                target_plan.target,
                self.map.graph,
                target_plan.allowed_cells,
                target_plan.pathfinding,
            )
        self.mark_full_screen_dirty(self.display)
        self.__consume_player_pellet()
        self.__static_layer = self.display.snapshot()

    def start_new_game(self) -> None:
        """Reset the game and actors before returning from the main menu.

        Returns:
            None: This method does not return a value.
        """
        self.game.start(self.game.state.mode)
        self.__ghosts = self.__create_ghosts()
        self.__pause_menu.reset_selection()
        self.reset_map()
        self.lives.set_lives(self.game.state.lives)
        self.score.set_score(self.game.state.scores)
        self.power_timer.set_time(self.game.state.power_remaining)

    def __create_ghosts(self) -> Dict[str, Ghost]:
        """Create fresh ghost behavior state for a new game."""
        return {
            "blinky": Blinky(self.__engine),
            "inky": Inky(engine=self.__engine),
            "clyde": Clyde(engine=self.__engine),
            "pinky": Pinky(engine=self.__engine),
        }

    def __configure_map_layout(self) -> None:
        """Recalculate the map grid and cell colliders for this display."""
        self.map.set_colliders(
            self.display.relative_width(RELATIVE_MAP_POS_X),
            self.display.relative_height(RELATIVE_MAP_POS_Y),
            self.display.relative_width(RELATIVE_MAP_WIDTH),
            self.display.relative_height(RELATIVE_MAP_HEIGHT),
        )

    def on_resolution_changed(self) -> None:
        """Resize the existing map and actors without resetting game state.

        Returns:
            None: This method does not return a value.
        """
        player_position = self.map.world_to_grid_position(
            self.__player.collider.world_position
        )
        ghost_positions = {
            ghost: self.map.world_to_grid_position(
                ghost.collider.world_position
            )
            for ghost in self.__ghosts.values()
        }

        self.__configure_map_layout()
        self.__player.update_layout(self.map, player_position)
        for ghost, position in ghost_positions.items():
            ghost.update_layout(self.map, position)

        self.__ghost_targets.clear()
        self.score.x = self.display.relative_width(0.6)
        self.power_timer.x = self.display.relative_width(0.35)
        self.level_display.x = self.display.relative_width(0.90)
        self.display.clear(0xFF000000)
        self.map.draw(self.display)
        if self.__engine.get_config_key("debug"):
            self.__debug_pannel.render(
                    self.display,
                    (self.display.relative_width(DEBUG_PANNEL_X),
                     self.display.relative_height(DEBUG_PANNEL_Y))
                )
        self.__static_layer = self.display.snapshot()
        self.clear_dirty_regions()
        self.mark_full_screen_dirty(self.display)
        self.lives.redraw()

    def render(self) -> None:
        """Restore and redraw only the changed areas of the backbuffer.

        Returns:
            None: This method does not return a value.
        """
        dirty_regions = self.restore_dirty_regions(
            self.display, self.__static_layer
        )
        self.map.render_pellets(self.display, dirty_regions)
        if self.game.state.running:
            debug: bool = self.__engine.get_config_key("debug")
            self.__player.draw(self.display, debug)
            for ghost in self.__ghosts.values():
                ghost.draw(self.display, debug)
            self.display.render()
            self.power_timer.draw(self.display)
            self.lives.draw(self.display, 0xFF000000)
            if debug:
                self.__debug_pannel.render_label(
                        self.display,
                        (
                            self.display.relative_width(DEBUG_PANNEL_X),
                            self.display.relative_height(DEBUG_PANNEL_Y)
                        )
                )
        else:
            self.__pause_menu.render(
                    self.display,
                    self.__pause_menu_position()
                )
            self.display.render()
            self.__pause_menu.render_label(
                    self.display,
                    self.__pause_menu_position()
                )

        self.play_timer.draw(self.display)
        self.score.draw(self.display)
        self.level_display.draw(self.display)
        self.clear_dirty_regions()

    def render_on_change(self) -> None:
        """Render on change method of MainScreen.

        Returns:
            None: This method does not return a value.
        """
        self.display.clear_window()
        self.display.clear(0xFFFF0000)
        if self.__engine.get_config_key("debug"):
            self.__debug_pannel.render(
                    self.display,
                    (self.display.relative_width(DEBUG_PANNEL_X),
                     self.display.relative_height(DEBUG_PANNEL_Y))
                )
        else:
            self.__reset_gamestate()
        self.mark_full_screen_dirty(self.display)
        self.lives.redraw()
        self.__dirty_region = (
            0, 0, self.display.width, self.display.height
        )

    def __reset_gamestate(self) -> None:
        """Clear cheat effects when returning with debug mode disabled."""
        self.game.state.reset_cheats()

    def update(self, delta_time: float, input_handler: InputHandler) -> None:
        """Update method for the MapScene Object.

        Args:
            delta_time (float): Elapsed time for this update.
            input_handler (InputHandler): Input handler to read input from.

        Returns:
            None: This method does not return a value.
        """
        if self.game.state.running:
            self.game.state.time_in_level(delta_time)
            self.play_timer.set_time(self.game.state.level_play_time)
            self.game.state.update_death_recovery(delta_time)
            self.game.state.update_power_remaining(delta_time)
            self.game.state.update_ghost_eat_slow(delta_time)
            if self.game.state.is_over():
                self.__set_blink_visibility(self.__player, True)
                old_visual_state = self.__player.visual_state
                self.__player.update_dead_animation(delta_time)
                if self.__player.visual_state != old_visual_state:
                    self.mark_dirty(self.movement_region(
                        self.__player.size, self.__player.position
                    ))
                if self.__player.dead_animation_end():
                    self.reset_map()
                    self.__engine.scene_manager.change_scene("game_over_scene")
                    return
                else:
                    return
            if not self.map.contain_pellet():
                self.reset_map()
                self.__engine.scene_manager.change_scene("endlevel_scene")
            if self.map.update_pellet_animation(delta_time):
                self.mark_dirty(*self.map.animated_pellet_regions)
            if self.__engine.get_config_key("debug"):
                self.game.state.mark_as_cheated()
                if input_handler.was_key_pressed(KEY_F1):
                    self.__engine.scene_manager.change_scene("cheat_scene")
                    return
                self.__handle_debug_key(input_handler)

            if input_handler.was_key_pressed(KEY_ESC):
                self.game.state.running = False
                return
            self.__update_player(input_handler, delta_time)
            self.__update_ghosts(delta_time)
            self.__check_player_ghost_collision()
            self.__update_blinking(delta_time)
            self.lives.set_lives(self.game.state.lives)
            self.score.set_score(self.game.state.scores)
            self.power_timer.set_time(self.game.state.power_remaining)
            state = self.game.state
            if state.mode is GameMode.ARCADE:
                max_level = int(self.__engine.get_config_key("max_level"))
                self.level_display.set_level(state.level, max_level)
            else:
                self.level_display.hide()
        else:
            self.__pause_menu.update(input_handler)

    def __update_blinking(self, delta_time: float) -> None:
        """Blink the player during recovery and ghosts while they wait at
        home."""
        self.__blink_elapsed += max(0.0, delta_time)
        phase_visible = (
            int(self.__blink_elapsed / BLINK_INTERVAL) % 2 == 0
        )
        game_state = self.game.state
        player_should_blink = (
            game_state.state is PacManState.DEAD
            or (
                game_state.state is PacManState.SUPER
                and game_state.power_remaining <= SUPER_BLINK_WARNING
            )
        )
        self.__set_blink_visibility(
            self.__player, not player_should_blink or phase_visible
        )
        for ghost in self.__ghosts.values():
            self.__set_blink_visibility(
                ghost,
                not ghost.is_waiting_to_respawn or phase_visible,
            )

    def __set_blink_visibility(
            self, entity: Player | Ghost, visible: bool
    ) -> None:
        """Update entity visibility and invalidate its region on a blink."""
        if entity.blink_visible == visible:
            return
        entity.blink_visible = visible
        self.mark_dirty(self.movement_region(entity.size, entity.position))

    def __update_player(
            self,
            input_handler: InputHandler,
            delta_time: float) -> None:
        """Updates the player position and direction depending on the
        InputHandler and the delta time."""
        old_position = self.__player.position
        old_center = self.__player.collider.world_position
        old_visual_state = self.__player.visual_state
        self.__player.super = (self.game.state.state == PacManState.SUPER)
        self.__player.update_direction(
            input_handler,
            self.map,
            self.__physics,
            delta_time,
            self.game.state.movement_speed,
        )
        self.__consume_player_pellet()
        new_position = self.__player.position
        position_changed = self.__player.collider.world_position != old_center
        visual_changed = self.__player.visual_state != old_visual_state
        if position_changed or visual_changed:
            regions = [self.movement_region(self.__player.size, new_position)]
            if position_changed:
                regions.append(
                    self.movement_region(self.__player.size, old_position)
                )
            self.mark_dirty(*regions)

    def __update_ghosts(
            self, delta_time: float,
    ) -> None:
        """Updates the ghost within the scene depending on the player
        position and the GameState."""
        for ghost in self.__ghosts.values():
            ghost_cell = self.map.cell_coordinates_at(
                ghost.collider.world_position
            )
            target_plan = ghost.compute_target(
                ghost.behaviour_context(
                    self.__player, self.map, self.game.state, self.__ghosts
                )
            )
            behaviour_target = (ghost.behaviour, target_plan)
            if self.__ghost_targets.get(ghost) != behaviour_target:
                ghost.compute_path(
                    ghost_cell,
                    target_plan.target,
                    self.map.graph,
                    target_plan.allowed_cells,
                    target_plan.pathfinding,
                )
                self.__ghost_targets[ghost] = behaviour_target
            old_ghost_position = ghost.position
            old_ghost_center = ghost.collider.world_position
            old_visual_state = ghost.visual_state
            ghost.update_movement(
                self.map, self.__physics, delta_time, self.game.state
            )
            position_changed = (
                ghost.collider.world_position != old_ghost_center
            )
            visual_changed = ghost.visual_state != old_visual_state
            if position_changed or visual_changed:
                regions = [
                    self.movement_region(ghost.size, ghost.position)
                ]
                if position_changed:
                    regions.append(
                        self.movement_region(ghost.size, old_ghost_position)
                    )
                self.mark_dirty(*regions)

    def __consume_player_pellet(self) -> None:
        """Consume and score the pellet in Pac-Man's current map cell."""
        pellet = self.map.consume_pellet_at(
            self.__player.collider.world_position
        )
        if pellet is None:
            return
        if self.map.is_corner(self.__player.collider.world_position):
            self.game.state.eat_fruit()
        else:
            self.game.state.eat_pac_dot()
        self.mark_dirty(self.map.cell_region(pellet.coordinate))

    def __check_player_ghost_collision(self) -> None:
        """Check if the ghost and the player are overlapping and change the
        PacManState or Ghost State in the GameState accordingly of the
        rules."""
        for ghost in self.__ghosts.values():
            if ghost.behaviour is Behaviour.DEAD:
                continue
            if self.game.state.state is PacManState.DEAD:
                continue

            collision = self.__physics.handle_collision(
                    self.__player.collider, ghost.collider
                )
            if collision is None:
                continue
            if ghost.behaviour is Behaviour.FLEAT:
                self.game.state.eat_ghost()
                ghost.change_behaviour(Behaviour.DEAD)
            elif ghost.behaviour is Behaviour.CHASE:
                if self.game.state.invulnerable:
                    continue
                old_position = self.__player.position
                self.game.state.lose_life()
                if self.game.state.lives <= 0:
                    self.__player.set_dead()
                self.__player.set_to_origin()
                self.mark_dirty(
                    self.movement_region(self.__player.size, old_position),
                    self.movement_region(
                        self.__player.size, self.__player.position
                    ),
                )
                break

    def __handle_debug_key(self, input_handler: InputHandler) -> None:
        """Method to handle the debug key with the input_handler."""
        if input_handler.was_key_pressed(KEY_F2):
            self.reset_map()
            return
        if input_handler.was_key_pressed(KEY_F3):
            for ghost in self.__ghosts.values():
                ghost.change_behaviour(Behaviour.DEAD)
            return
        if input_handler.was_key_pressed(KEY_F4):
            if self.game.state.state is PacManState.NORMAL:
                self.game.state.state = PacManState.SUPER
            elif self.game.state.state is PacManState.SUPER:
                self.game.state.state = PacManState.NORMAL
            return
        if input_handler.was_key_pressed(KEY_F5):
            self.__engine.scene_manager.change_scene("endlevel_scene")
            return
        self.__debug_pannel.components[1].add_label(
                f"FPS: {self.__engine.fps:.0f}"
            )
        self.__debug_pannel.components[2].add_label(
                f"Speed: {self.game.state.speed:.1f}x"
            )
        self.__debug_pannel.components[3].add_label(
                f"State: {self.game.state.state.name}"
            )

    def __toggle_pause(self) -> None:
        """Toggle the pause menu."""
        self.game.state.running = not self.game.state.running
        self.mark_dirty(self.__pause_menu_region())

    def __pause_menu_position(self) -> tuple[int, int]:
        """Return the pause menu’s screen position."""
        return (
            self.display.relative_width(PAUSE_MENU_POSITION[0]),
            self.display.relative_height(PAUSE_MENU_POSITION[1]),
        )

    def __pause_menu_region(self) -> tuple[int, int, int, int]:
        """Return the screen region occupied by the pause menu."""
        x, y = self.__pause_menu_position()
        return (
            x,
            y,
            max(1, self.display.relative_width(PAUSE_MENU_SIZE[0])),
            max(1, self.display.relative_height(PAUSE_MENU_SIZE[1])),
        )

    def __config_scene(self) -> None:
        """Configure the active map scene."""
        self.__engine.scene_manager.change_scene("option_scene")

    def __exit(self) -> None:
        """Leave the current map scene."""
        self.__engine.scene_manager.change_scene("main_scene")
