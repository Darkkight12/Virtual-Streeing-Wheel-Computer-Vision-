from dataclasses import dataclass
from pathlib import Path
import time
from typing import List, Optional, Sequence, Tuple

import cv2
import mediapipe as mp
import numpy as np


Point = Tuple[int, int]


@dataclass(frozen=True)
class TrackedHand:
    label: str
    wrist: Point
    landmarks: Sequence[Point]


class HandTracker:
    def __init__(
        self,
        model_path: Path,
        max_num_hands: int = 2,
        min_detection_confidence: float = 0.65,
        min_tracking_confidence: float = 0.65,
    ) -> None:
        if not model_path.exists():
            raise FileNotFoundError(
                f"Hand landmarker model not found at {model_path}. "
                "Download hand_landmarker.task into the assets folder."
            )

        options = mp.tasks.vision.HandLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(model_asset_path=str(model_path)),
            running_mode=mp.tasks.vision.RunningMode.VIDEO,
            num_hands=max_num_hands,
            min_hand_detection_confidence=min_detection_confidence,
            min_hand_presence_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence,
        )
        self._landmarker = mp.tasks.vision.HandLandmarker.create_from_options(options)
        self._last_timestamp_ms = 0

    def find_hands(self, frame) -> List[TrackedHand]:
        image_height, image_width = frame.shape[:2]
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=np.ascontiguousarray(rgb_frame),
        )
        timestamp_ms = self._next_timestamp_ms()
        results = self._landmarker.detect_for_video(mp_image, timestamp_ms)

        if not results.hand_landmarks:
            return []

        tracked_hands: List[TrackedHand] = []
        handedness = results.handedness or []

        for index, hand_landmarks in enumerate(results.hand_landmarks):
            landmarks = [
                (int(point.x * image_width), int(point.y * image_height))
                for point in hand_landmarks
            ]

            label = "Unknown"
            if index < len(handedness) and handedness[index]:
                label = handedness[index][0].category_name

            tracked_hands.append(
                TrackedHand(
                    label=label,
                    wrist=landmarks[0],
                    landmarks=landmarks,
                )
            )

        tracked_hands.sort(key=lambda hand: hand.wrist[0])
        return tracked_hands

    @staticmethod
    def get_steering_points(hands: Sequence[TrackedHand]) -> Optional[Tuple[Point, Point]]:
        if len(hands) < 2:
            return None

        left_hand = hands[0]
        right_hand = hands[-1]
        return left_hand.wrist, right_hand.wrist

    @staticmethod
    def is_fist(hand: TrackedHand) -> bool:
        if len(hand.landmarks) < 21:
            return False

        curled_fingers = 0
        for tip_index, pip_index in ((8, 6), (12, 10), (16, 14), (20, 18)):
            tip_y = hand.landmarks[tip_index][1]
            pip_y = hand.landmarks[pip_index][1]
            if tip_y > pip_y:
                curled_fingers += 1

        return curled_fingers >= 3

    def close(self) -> None:
        self._landmarker.close()

    def _next_timestamp_ms(self) -> int:
        timestamp_ms = int(time.monotonic() * 1000)
        if timestamp_ms <= self._last_timestamp_ms:
            timestamp_ms = self._last_timestamp_ms + 1

        self._last_timestamp_ms = timestamp_ms
        return timestamp_ms
