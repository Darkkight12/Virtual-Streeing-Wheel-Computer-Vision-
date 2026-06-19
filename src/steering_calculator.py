import math
from dataclasses import dataclass
from enum import Enum
from typing import Optional, Tuple

from src.config import LEFT_THRESHOLD, RIGHT_THRESHOLD, SMOOTHING_FACTOR


Point = Tuple[int, int]


class Direction(str, Enum):
    LEFT = "LEFT"
    RIGHT = "RIGHT"
    STRAIGHT = "STRAIGHT"


@dataclass(frozen=True)
class SteeringState:
    raw_angle: float
    corrected_angle: float
    smoothed_angle: float
    direction: Direction


class SteeringCalculator:
    def __init__(
        self,
        left_threshold: float = LEFT_THRESHOLD,
        right_threshold: float = RIGHT_THRESHOLD,
        smoothing_factor: float = SMOOTHING_FACTOR,
    ) -> None:
        if left_threshold >= right_threshold:
            raise ValueError("left_threshold must be lower than right_threshold.")

        if not 0.0 <= smoothing_factor < 1.0:
            raise ValueError("smoothing_factor must be in the range [0.0, 1.0).")

        self.left_threshold = left_threshold
        self.right_threshold = right_threshold
        self.smoothing_factor = smoothing_factor
        self.center_angle = 0.0
        self._smoothed_angle: Optional[float] = None
        self._is_calibrated = False

    @property
    def is_calibrated(self) -> bool:
        return self._is_calibrated

    @staticmethod
    def calculate_angle(left_point: Point, right_point: Point) -> float:
        dx = right_point[0] - left_point[0]
        dy = right_point[1] - left_point[1]

        if dx == 0 and dy == 0:
            return 0.0

        return math.degrees(math.atan2(dy, dx))

    def update(self, left_point: Point, right_point: Point) -> SteeringState:
        raw_angle = self.calculate_angle(left_point, right_point)
        corrected_angle = raw_angle - self.center_angle
        smoothed_angle = self._smooth(corrected_angle)
        direction = self.direction_from_angle(
            smoothed_angle,
            self.left_threshold,
            self.right_threshold,
        )

        return SteeringState(
            raw_angle=raw_angle,
            corrected_angle=corrected_angle,
            smoothed_angle=smoothed_angle,
            direction=direction,
        )

    def calibrate(self, raw_angle: float) -> None:
        self.center_angle = raw_angle
        self._smoothed_angle = 0.0
        self._is_calibrated = True

    def reset_calibration(self) -> None:
        self.center_angle = 0.0
        self._smoothed_angle = None
        self._is_calibrated = False

    def reset_smoothing(self) -> None:
        self._smoothed_angle = None

    def _smooth(self, angle: float) -> float:
        if self._smoothed_angle is None:
            self._smoothed_angle = angle
            return angle

        self._smoothed_angle = (
            self.smoothing_factor * self._smoothed_angle
            + (1.0 - self.smoothing_factor) * angle
        )
        return self._smoothed_angle

    @staticmethod
    def direction_from_angle(
        angle: float,
        left_threshold: float = LEFT_THRESHOLD,
        right_threshold: float = RIGHT_THRESHOLD,
    ) -> Direction:
        if angle < left_threshold:
            return Direction.LEFT
        if angle > right_threshold:
            return Direction.RIGHT
        return Direction.STRAIGHT
