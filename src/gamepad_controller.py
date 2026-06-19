import platform
from typing import Iterable, Optional, Protocol

import numpy as np

try:
    import vgamepad as vg
except ImportError:
    vg = None


class GamepadBackend(Protocol):
    def left_joystick_float(self, x_value_float: float, y_value_float: float) -> None:
        ...

    def left_trigger_float(self, value_float: float) -> None:
        ...

    def right_trigger_float(self, value_float: float) -> None:
        ...

    def update(self) -> None:
        ...


class GamepadController:
    def __init__(
        self,
        auto_accelerate: bool = True,
        enabled: bool = True,
        steering_max_angle: float = 45.0,
        steering_deadzone: float = 0.03,
        backend: Optional[GamepadBackend] = None,
    ) -> None:
        if steering_max_angle <= 0.0:
            raise ValueError("steering_max_angle must be greater than 0.")

        if not 0.0 <= steering_deadzone < 1.0:
            raise ValueError("steering_deadzone must be in the range [0.0, 1.0).")

        self.auto_accelerate = auto_accelerate
        self.enabled = enabled
        self.steering_max_angle = steering_max_angle
        self.steering_deadzone = steering_deadzone
        self._backend = backend if enabled else None
        self._steering = 0.0
        self._accelerate = 0.0
        self._brake = 0.0

        if enabled and self._backend is None:
            self._backend = self._get_default_backend()

        if enabled and self._backend is None:
            platform_hint = ""
            if platform.system() != "Windows":
                platform_hint = " Analog virtual Xbox control is supported on Windows."

            raise RuntimeError(
                "vgamepad is required for analog gamepad control. "
                "Install it with `pip install -r requirements.txt`."
                f"{platform_hint}"
            )

    @property
    def backend_name(self) -> str:
        if not self.enabled or self._backend is None:
            return "disabled"

        module = self._backend.__class__.__module__
        if module and module != "builtins":
            return module.split(".")[0]

        return self._backend.__class__.__name__

    @property
    def pressed_keys(self) -> Iterable[str]:
        controls = []

        if abs(self._steering) > 0.0:
            controls.append(f"LX {self._steering:+.2f}")
        if self._accelerate > 0.0:
            controls.append(f"RT {self._accelerate:.2f}")
        if self._brake > 0.0:
            controls.append(f"LT {self._brake:.2f}")

        return tuple(controls)

    def update(self, steering_angle: float, hands_detected: bool, braking: bool = False) -> None:
        if not hands_detected:
            self.release_all_keys()
            return

        self._steering = self._angle_to_stick(steering_angle)

        if braking:
            self._accelerate = 0.0
            self._brake = 1.0
        else:
            self._accelerate = 1.0 if self.auto_accelerate else 0.0
            self._brake = 0.0

        self._send_report()

    def release_all_keys(self) -> None:
        self._steering = 0.0
        self._accelerate = 0.0
        self._brake = 0.0
        self._send_report()

    def _angle_to_stick(self, angle: float) -> float:
        stick_value = float(np.clip(angle / self.steering_max_angle, -1.0, 1.0))
        if abs(stick_value) < self.steering_deadzone:
            return 0.0

        return stick_value

    def _send_report(self) -> None:
        if not self.enabled or self._backend is None:
            return

        self._backend.left_joystick_float(
            x_value_float=self._steering,
            y_value_float=0.0,
        )
        self._backend.right_trigger_float(value_float=self._accelerate)
        self._backend.left_trigger_float(value_float=self._brake)
        self._backend.update()

    @staticmethod
    def _get_default_backend() -> Optional[GamepadBackend]:
        if vg is None:
            return None

        return vg.VX360Gamepad()
