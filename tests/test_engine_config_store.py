import signal
from typing import Any

import pytest

from Engine.Engine import Engine
from Engine.FileManager import FileManager
from Engine.FileManager.Loader import Loader
from Engine.InputHandler.KeyCode import KEY_C, KEY_CONTROL_LEFT, KEY_CONTROL_RIGHT


class FakeSession:
    def mlx_loop_hook(
            self, _mlx_ptr: Any, _callback: Any, _param: Any
    ) -> None:
        pass

    def mlx_loop(self, _mlx_ptr: Any) -> None:
        pass

    def mlx_release(self, _mlx_ptr: Any) -> None:
        pass


class FakeWindow:
    def close(self) -> None:
        pass


class FakeInputHandler:
    def __init__(
            self,
            keys_pressed: set[int] | None = None,
            keys_down: set[int] | None = None,
    ) -> None:
        self.keys_pressed = keys_pressed or set()
        self.keys_down = keys_down or set()

    def register_hooks(self) -> None:
        pass

    def was_key_pressed(self, key: int) -> bool:
        return key in self.keys_pressed

    def is_key_down(self, key: int) -> bool:
        return key in self.keys_down

    def end_frame(self) -> None:
        pass


class RecordingConfigLoader(Loader):
    def __init__(self) -> None:
        self.store_calls = 0

    def load(self) -> dict[str, Any]:
        return {}

    def store(self) -> None:
        self.store_calls += 1


def test_engine_stores_its_config_loader_when_the_loop_exits() -> None:
    engine = Engine.__new__(Engine)
    config_loader = RecordingConfigLoader()
    engine._Engine__config_loader = config_loader
    engine._Engine__file_manager = FileManager()
    engine._session = FakeSession()  # type: ignore[assignment]
    engine._mlx_ptr = "mlx"
    engine._window = FakeWindow()  # type: ignore[assignment]
    engine._input_handler = FakeInputHandler()  # type: ignore[assignment]

    engine.run(object())  # type: ignore[arg-type]

    assert config_loader.store_calls == 1


def test_engine_handles_shutdown_signals_and_restores_handlers(
        monkeypatch: pytest.MonkeyPatch,
) -> None:
    shutdown_signals = [signal.SIGINT, signal.SIGTERM]
    if hasattr(signal, "SIGHUP"):
        shutdown_signals.append(signal.SIGHUP)

    previous_handlers = {
        shutdown_signal: object()
        for shutdown_signal in shutdown_signals
    }
    installed_handlers: dict[signal.Signals, Any] = {}
    restored_handlers: dict[signal.Signals, Any] = {}

    def fake_getsignal(shutdown_signal: signal.Signals) -> Any:
        return previous_handlers[shutdown_signal]

    def fake_signal(
            shutdown_signal: signal.Signals, handler: Any
    ) -> None:
        if callable(handler):
            installed_handlers[shutdown_signal] = handler
        else:
            restored_handlers[shutdown_signal] = handler

    monkeypatch.setattr(signal, "getsignal", fake_getsignal)
    monkeypatch.setattr(signal, "signal", fake_signal)

    class SignalSession(FakeSession):
        def __init__(self) -> None:
            self.loop_callback: Any = None
            self.loop_exited = False

        def mlx_loop_hook(
                self, _mlx_ptr: Any, callback: Any, _param: Any
        ) -> None:
            self.loop_callback = callback

        def mlx_loop(self, _mlx_ptr: Any) -> None:
            installed_handlers[signal.SIGTERM](signal.SIGTERM, None)
            self.loop_callback(None)

        def mlx_loop_exit(self, _mlx_ptr: Any) -> None:
            self.loop_exited = True

    engine = Engine.__new__(Engine)
    config_loader = RecordingConfigLoader()
    session = SignalSession()
    engine._Engine__config_loader = config_loader
    engine._Engine__file_manager = FileManager()
    engine._session = session  # type: ignore[assignment]
    engine._mlx_ptr = "mlx"
    engine._window = FakeWindow()  # type: ignore[assignment]
    engine._input_handler = FakeInputHandler()  # type: ignore[assignment]

    engine.run(object())  # type: ignore[arg-type]

    assert set(installed_handlers) == set(shutdown_signals)
    assert restored_handlers == previous_handlers
    assert session.loop_exited
    assert config_loader.store_calls == 1


@pytest.mark.parametrize("control_key", [KEY_CONTROL_LEFT, KEY_CONTROL_RIGHT])
def test_engine_exits_when_ctrl_c_is_pressed_in_game_window(
        control_key: int,
) -> None:
    class ShortcutSession(FakeSession):
        def __init__(self) -> None:
            self.frame_callback: Any = None
            self.loop_exited = False

        def mlx_loop_hook(
                self, _mlx_ptr: Any, callback: Any, _param: Any
        ) -> None:
            self.frame_callback = callback

        def mlx_loop(self, _mlx_ptr: Any) -> None:
            self.frame_callback(None)

        def mlx_loop_exit(self, _mlx_ptr: Any) -> None:
            self.loop_exited = True

    engine = Engine.__new__(Engine)
    config_loader = RecordingConfigLoader()
    session = ShortcutSession()
    engine._Engine__config_loader = config_loader
    engine._Engine__file_manager = FileManager()
    engine._session = session  # type: ignore[assignment]
    engine._mlx_ptr = "mlx"
    engine._window = FakeWindow()  # type: ignore[assignment]
    engine._input_handler = FakeInputHandler(
        keys_pressed={KEY_C},
        keys_down={control_key},
    )  # type: ignore[assignment]

    engine.run(object())  # type: ignore[arg-type]

    assert session.loop_exited
    assert config_loader.store_calls == 1
