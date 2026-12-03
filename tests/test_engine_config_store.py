from typing import Any

from Engine.Engine import Engine
from Engine.FileManager import FileManager
from Engine.FileManager.Loader import Loader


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
    def register_hooks(self) -> None:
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
