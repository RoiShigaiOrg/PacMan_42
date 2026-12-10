from Game.GameState import GameMode, PacManState
from Game.GameState.ArcadeMode import ArcadeMode
from Game.GameState.GameStateFactory import GameStateFactory
from game_engine_stub import FakeGameEngine


def test_new_game() -> None:
    stats = ArcadeMode(FakeGameEngine(lives=3))
    assert (stats.scores, stats.lives, stats.level) == (0, 3, 1)
    assert stats.state == PacManState.NORMAL
    assert not stats.is_over()


def test_level_play_time_resets_without_resetting_total_play_time() -> None:
    stats = ArcadeMode(FakeGameEngine())
    stats.time_in_level(12.5)

    assert stats.play_time == 12.5
    assert stats.level_play_time == 12.5

    stats.next_level()

    assert stats.level_play_time == 0.0
    assert stats.play_time == 12.5

    stats.time_in_level(1.0)
    assert stats.level_play_time == 1.0
    assert stats.play_time == 13.5


def test_ghost_combo_doubles() -> None:
    stats = ArcadeMode(FakeGameEngine())
    stats.eat_fruit()
    assert stats.state == PacManState.SUPER
    assert [stats.eat_ghost() for _ in range(5)] == [200, 400, 800, 1600, 1600]


def test_eating_ghost_temporarily_slows_entity_movement() -> None:
    stats = ArcadeMode(FakeGameEngine())
    stats.speed = 2.0

    stats.eat_ghost()

    assert stats.speed == 2.0
    assert stats.movement_speed == 0.4

    stats.update_ghost_eat_slow(0.05)
    assert stats.movement_speed == 0.4

    stats.update_ghost_eat_slow(0.16)
    assert stats.movement_speed == 2.0


def test_eating_another_ghost_refreshes_the_slowdown() -> None:
    stats = ArcadeMode(FakeGameEngine())
    stats.eat_ghost()
    stats.update_ghost_eat_slow(0.08)

    stats.eat_ghost()
    stats.update_ghost_eat_slow(0.05)

    assert stats.movement_speed == 0.2

    stats.update_ghost_eat_slow(0.16)
    assert stats.movement_speed == 1.0


def test_extra_life_given_once() -> None:
    stats = ArcadeMode(FakeGameEngine(lives=3))
    stats.add_point(10000)
    stats.add_point(10000)
    assert stats.lives == 4


def test_losing_every_life_ends_the_game() -> None:
    stats = ArcadeMode(FakeGameEngine(lives=2))
    stats.lose_life()
    assert stats.state == PacManState.DEAD
    stats.lose_life()
    assert stats.is_over()


def test_death_state_expires_after_shared_recovery_duration() -> None:
    stats = ArcadeMode(FakeGameEngine())
    stats.lose_life()

    assert stats.state is PacManState.DEAD
    assert stats.death_recovery_remaining == 3.0

    stats.update_death_recovery(2.5)

    assert stats.state is PacManState.DEAD
    assert stats.death_recovery_remaining == 0.5

    stats.update_death_recovery(0.5)

    assert stats.state is PacManState.NORMAL
    assert stats.death_recovery_remaining == 0.0


def test_reset_clears_run_values_and_cheat_marker() -> None:
    stats = ArcadeMode(FakeGameEngine())
    stats.mark_as_cheated()
    stats.invulnerable = True
    stats.add_point(500)
    stats.lives = 1
    stats.speed = 2.0

    stats.reset_stats()

    assert stats.scores == 0
    assert stats.lives == 3
    assert stats.speed == 1.0
    assert not stats.invulnerable
    assert not stats.cheated()


def test_reset_cheats_restores_level_speed_and_disables_invulnerability() -> None:
    stats = ArcadeMode(FakeGameEngine())
    for _ in range(4):
        stats.next_level()
    expected_speed = stats.speed

    stats.speed = 2.5
    stats.invulnerable = True
    stats.reset_cheats()

    assert stats.speed == expected_speed
    assert not stats.invulnerable


def test_factory_start_replaces_cheated_state_with_fresh_config() -> None:
    game = GameStateFactory(FakeGameEngine(lives=2))
    previous = game.state
    previous.lives = 5
    previous.scores = 9000
    previous.speed = 2.0
    previous.mark_as_cheated()

    current = game.start(GameMode.ARCADE)

    assert current is not previous
    assert (current.lives, current.scores, current.speed) == (2, 0, 1.0)
    assert not current.cheated()
