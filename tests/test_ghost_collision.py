from Engine.Graphics import MlxDisplay
from Engine.Physics import AABB, Collider, PhysicsEngine, Vector2
from Engine.SceneManager.Scene.Scene import Scene
from Game.GameState import PacManState
from Game.Ghosts.Behaviours import BlinkyChaseBehaviour
from Game.Ghosts.Ghost import Behaviour, Ghost
from Game.MapGeneration.MapGeneration import Map
from Game.Scenes.MapScene import MapScene
from Game.GameState.GameStateFactory import GameStateFactory
from game_engine_stub import FakeGameEngine


class CollisionGhost(Ghost):
    def __init__(
            self,
            position: Vector2,
            behaviour: Behaviour = Behaviour.CHASE,
    ) -> None:
        super().__init__(chase_behaviour=BlinkyChaseBehaviour())
        self._collider = Collider(AABB(Vector2(5.0, 5.0)), position)
        self.change_behaviour(behaviour)

    def init_ghost(self, _display: MlxDisplay, _actual_map: Map) -> None:
        pass

    def _chase(self, target: tuple[int, int]) -> tuple[int, int]:
        return target


def make_scene(
        ghosts: dict[str, CollisionGhost],
        player_position: Vector2 = Vector2(10.0, 10.0),
) -> MapScene:
    scene = MapScene.__new__(MapScene)
    Scene.__init__(scene)
    scene._MapScene__ghosts = ghosts
    scene._MapScene__player = type(
        "PlayerStub", (), {
            "collider": Collider(AABB(Vector2(5.0, 5.0)), player_position),
            "size": (10, 10),
            "position": (
                round(player_position.x - 5), round(player_position.y - 5)
            ),
            "set_to_origin": lambda self: setattr(
                self, "position", (0, 0)
            ),
        }
    )()
    scene._MapScene__physics = PhysicsEngine()
    scene.game = GameStateFactory(FakeGameEngine())
    return scene


def check_collisions(scene: MapScene) -> None:
    scene._MapScene__check_player_ghost_collision()


def test_non_overlapping_ghost_does_not_affect_pacman() -> None:
    ghost = CollisionGhost(Vector2(30.0, 10.0))
    scene = make_scene({"blinky": ghost})

    check_collisions(scene)

    assert scene.game.state.lives == 3
    assert scene.game.state.state is PacManState.NORMAL
    assert ghost.behaviour is Behaviour.CHASE


def test_chasing_ghost_collision_costs_one_life() -> None:
    ghost = CollisionGhost(Vector2(18.0, 10.0))
    scene = make_scene({"blinky": ghost})

    check_collisions(scene)

    assert scene.game.state.lives == 2
    assert scene.game.state.state is PacManState.DEAD
    assert ghost.behaviour is Behaviour.CHASE


def test_stationary_player_collision_dirties_old_and_origin_footprints(
) -> None:
    ghost = CollisionGhost(Vector2(38.0, 30.0))
    scene = make_scene({"blinky": ghost}, Vector2(30.0, 30.0))

    check_collisions(scene)

    assert scene.dirty_regions == (
        (25, 25, 10, 10),
        (0, 0, 10, 10),
    )


def test_invulnerable_pacman_is_not_hurt_by_chasing_ghost() -> None:
    ghost = CollisionGhost(Vector2(18.0, 10.0))
    scene = make_scene({"blinky": ghost})
    scene.game.state.invulnerable = True

    check_collisions(scene)

    assert scene.game.state.lives == 3
    assert scene.game.state.state is PacManState.NORMAL
    assert ghost.behaviour is Behaviour.CHASE


def test_fleeing_ghost_collision_awards_points_and_kills_ghost() -> None:
    ghost = CollisionGhost(Vector2(18.0, 10.0), Behaviour.FLEAT)
    scene = make_scene({"blinky": ghost})
    scene.game.state.state = PacManState.SUPER
    scene.game.state.invulnerable = True

    check_collisions(scene)

    assert scene.game.state.scores == 200
    assert scene.game.state.lives == 3
    assert ghost.behaviour is Behaviour.DEAD


def test_dead_ghost_collision_has_no_effect() -> None:
    ghost = CollisionGhost(Vector2(18.0, 10.0), Behaviour.DEAD)
    scene = make_scene({"blinky": ghost})
    scene.game.state.state = PacManState.SUPER

    check_collisions(scene)

    assert scene.game.state.scores == 0
    assert scene.game.state.lives == 3
    assert ghost.behaviour is Behaviour.DEAD


def test_overlapping_chase_ghost_does_not_cost_lives_after_death() -> None:
    ghost = CollisionGhost(Vector2(18.0, 10.0))
    scene = make_scene({"blinky": ghost})

    check_collisions(scene)
    check_collisions(scene)

    assert scene.game.state.lives == 2
    assert scene.game.state.state is PacManState.DEAD
