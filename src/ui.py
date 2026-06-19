from pathlib import Path
from typing import Iterable, Optional, Sequence

import cv2
import numpy as np

from src.config import UI_ACCENT_COLOR, UI_PANEL_COLOR, UI_TEXT_COLOR, UI_WARNING_COLOR
from src.hand_tracker import TrackedHand
from src.steering_calculator import SteeringState


class SteeringUI:
    def __init__(self, window_name: str, wheel_image_path: Optional[Path] = None) -> None:
        self.window_name = window_name
        self.wheel_image = None
        if wheel_image_path and wheel_image_path.exists():
            self.wheel_image = cv2.imread(str(wheel_image_path), cv2.IMREAD_UNCHANGED)

    def draw(
        self,
        frame,
        hands: Sequence[TrackedHand],
        state: Optional[SteeringState],
        fps: float,
        pressed_keys: Iterable[str],
        calibrated: bool,
        message: str,
    ) -> None:
        self._draw_hands(frame, hands)
        self._draw_dashboard(frame, state, fps, hands, pressed_keys, calibrated, message)
        self._draw_virtual_wheel(frame, state)

    def _draw_hands(self, frame, hands: Sequence[TrackedHand]) -> None:
        for hand in hands:
            cv2.circle(frame, hand.wrist, 12, UI_ACCENT_COLOR, -1)
            cv2.circle(frame, hand.wrist, 18, (255, 255, 255), 2)

        if len(hands) >= 2:
            cv2.line(frame, hands[0].wrist, hands[-1].wrist, UI_WARNING_COLOR, 4)

    def _draw_dashboard(
        self,
        frame,
        state: Optional[SteeringState],
        fps: float,
        hands: Sequence[TrackedHand],
        pressed_keys: Iterable[str],
        calibrated: bool,
        message: str,
    ) -> None:
        panel_x, panel_y = 20, 20
        panel_width, panel_height = 360, 210
        cv2.rectangle(
            frame,
            (panel_x, panel_y),
            (panel_x + panel_width, panel_y + panel_height),
            UI_PANEL_COLOR,
            -1,
        )
        cv2.rectangle(
            frame,
            (panel_x, panel_y),
            (panel_x + panel_width, panel_y + panel_height),
            UI_ACCENT_COLOR,
            2,
        )

        direction = state.direction.value if state else "WAITING"
        angle = state.smoothed_angle if state else 0.0
        keys = ", ".join(pressed_keys) if pressed_keys else "none"
        calibration = "yes" if calibrated else "no"

        rows = [
            ("Angle", f"{angle:6.1f} deg"),
            ("Direction", direction),
            ("FPS", f"{fps:5.1f}"),
            ("Hands", str(len(hands))),
            ("Keys", keys),
            ("Calibrated", calibration),
            ("Status", message),
        ]

        for row_index, (label, value) in enumerate(rows):
            y = panel_y + 34 + row_index * 25
            cv2.putText(
                frame,
                f"{label}:",
                (panel_x + 16, y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.62,
                UI_TEXT_COLOR,
                2,
                cv2.LINE_AA,
            )
            cv2.putText(
                frame,
                value,
                (panel_x + 150, y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.62,
                UI_ACCENT_COLOR if label == "Direction" else UI_TEXT_COLOR,
                2,
                cv2.LINE_AA,
            )

    def _draw_virtual_wheel(self, frame, state: Optional[SteeringState]) -> None:
        height, width = frame.shape[:2]
        center = (width - 165, height - 145)
        radius = 92
        angle = 0.0 if state is None else float(np.clip(state.smoothed_angle, -45.0, 45.0))

        cv2.circle(frame, center, radius, (35, 39, 48), -1)
        cv2.circle(frame, center, radius, UI_TEXT_COLOR, 5)
        cv2.circle(frame, center, 18, UI_ACCENT_COLOR, -1)

        rotation = np.radians(angle)
        spoke_angles = [rotation, rotation + 2.1, rotation - 2.1]
        for spoke_angle in spoke_angles:
            end_x = int(center[0] + np.cos(spoke_angle) * (radius - 14))
            end_y = int(center[1] + np.sin(spoke_angle) * (radius - 14))
            cv2.line(frame, center, (end_x, end_y), UI_TEXT_COLOR, 5)

        cv2.putText(
            frame,
            "Q quit | C calibrate | R reset",
            (center[0] - 128, center[1] + radius + 34),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.52,
            UI_TEXT_COLOR,
            2,
            cv2.LINE_AA,
        )
