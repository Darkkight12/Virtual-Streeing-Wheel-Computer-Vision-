from typing import Dict, Iterable, Optional, Protocol, Set

from src.steering_calculator import Direction

try:
    import pydirectinput
except ImportError:
    pydirectinput = None

try:
    import pyautogui
except ImportError:
    pyautogui = None


class KeyboardBackend(Protocol):
    def keyDown(self, key: str) -> None:
        ...

    def keyUp(self, key: str) -> None:
        ...


class KeyboardController:
    def __init__(
        self,
        profile: Dict[str, str],
        auto_accelerate: bool = True,
        enabled: bool = True,
        backend: Optional[KeyboardBackend] = None,
    ) -> None:
        self.profile = profile
        self.auto_accelerate = auto_accelerate
        self.enabled = enabled
        self._backend = backend if enabled else None
        self._pressed_keys: Set[str] = set()

        if enabled and self._backend is None:
            self._backend = self._get_default_backend()

        if enabled and self._backend is None:
            raise RuntimeError(
                "pydirectinput or pyautogui is required when keyboard control is enabled."
            )

        if self._backend is not None and hasattr(self._backend, "PAUSE"):
            self._backend.PAUSE = 0

    @property
    def backend_name(self) -> str:
        if not self.enabled or self._backend is None:
            return "disabled"

        return getattr(self._backend, "__name__", self._backend.__class__.__name__)

    @property
    def pressed_keys(self) -> Iterable[str]:
        return tuple(sorted(self._pressed_keys))

    def update(self, direction: Direction, hands_detected: bool, braking: bool = False) -> None:
        if not hands_detected:
            self.release_all_keys()
            return

        if braking:
            self._release(self.profile["accelerate"])
            self._press(self.profile["brake"])
        else:
            self._release(self.profile["brake"])
            if self.auto_accelerate:
                self._press(self.profile["accelerate"])

        if direction == Direction.LEFT:
            self._release(self.profile["right"])
            self._press(self.profile["left"])
        elif direction == Direction.RIGHT:
            self._release(self.profile["left"])
            self._press(self.profile["right"])
        else:
            self._release(self.profile["left"])
            self._release(self.profile["right"])

    def release_all_keys(self) -> None:
        for key in sorted(self._pressed_keys):
            self._release(key)

    def _press(self, key: str) -> None:
        if key in self._pressed_keys:
            return

        if self.enabled and self._backend is not None:
            self._backend.keyDown(key)
        self._pressed_keys.add(key)

    def _release(self, key: str) -> None:
        if key not in self._pressed_keys:
            return

        if self.enabled and self._backend is not None:
            self._backend.keyUp(key)
        self._pressed_keys.remove(key)

    @staticmethod
    def _get_default_backend() -> Optional[KeyboardBackend]:
        if pydirectinput is not None:
            return pydirectinput

        return pyautogui
