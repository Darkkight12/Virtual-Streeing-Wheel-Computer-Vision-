import argparse
import time
from pathlib import Path

import cv2

from src.config import (
    AUTO_ACCELERATE,
    CAMERA_INDEX,
    DEFAULT_INPUT_MODE,
    DEFAULT_PROFILE,
    ENABLE_GESTURE_BRAKE,
    FRAME_HEIGHT,
    FRAME_WIDTH,
    GAMEPAD_STEERING_DEADZONE,
    GAMEPAD_STEERING_MAX_ANGLE,
    GAME_PROFILES,
    WINDOW_NAME,
)
from src.gamepad_controller import GamepadController
from src.hand_tracker import HandTracker
from src.keyboard_controller import KeyboardController
from src.steering_calculator import SteeringCalculator
from src.ui import SteeringUI


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Control racing games with a webcam steering wheel.")
    parser.add_argument("--camera", type=int, default=CAMERA_INDEX, help="Webcam index to open.")
    parser.add_argument(
        "--input-mode",
        choices=("keyboard", "gamepad"),
        default=DEFAULT_INPUT_MODE,
        help="Send either digital keyboard input or analog virtual Xbox controller input.",
    )
    parser.add_argument(
        "--profile",
        choices=sorted(GAME_PROFILES),
        default=DEFAULT_PROFILE,
        help="Keyboard control profile. Ignored in gamepad mode.",
    )
    parser.add_argument(
        "--steering-max-angle",
        type=float,
        default=GAMEPAD_STEERING_MAX_ANGLE,
        help="Hand angle that maps to full analog steering in gamepad mode.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show tracking without sending keyboard input.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        print(f"Error: webcam index {args.camera} could not be opened.")
        return 1

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)

    tracker = HandTracker(model_path=Path(__file__).parent / "assets" / "hand_landmarker.task")
    calculator = SteeringCalculator()
    if args.input_mode == "gamepad":
        controller = GamepadController(
            auto_accelerate=AUTO_ACCELERATE,
            enabled=not args.dry_run,
            steering_max_angle=args.steering_max_angle,
            steering_deadzone=GAMEPAD_STEERING_DEADZONE,
        )
    else:
        controller = KeyboardController(
            profile=GAME_PROFILES[args.profile],
            auto_accelerate=AUTO_ACCELERATE,
            enabled=not args.dry_run,
        )
    ui = SteeringUI(
        window_name=WINDOW_NAME,
        wheel_image_path=Path(__file__).parent / "assets" / "steering_wheel.png",
    )

    previous_time = time.time()
    last_state = None
    status_message = f"Input backend: {controller.backend_name}"

    try:
        while True:
            success, frame = cap.read()
            if not success:
                print("Error: webcam frame could not be read.")
                return 1

            frame = cv2.flip(frame, 1)
            hands = tracker.find_hands(frame)
            steering_points = tracker.get_steering_points(hands)

            current_time = time.time()
            elapsed = max(current_time - previous_time, 1e-6)
            fps = 1.0 / elapsed
            previous_time = current_time

            braking = False
            if steering_points is None:
                controller.release_all_keys()
                status_message = "Show both hands to start"
            else:
                left_point, right_point = steering_points
                last_state = calculator.update(left_point, right_point)
                braking = ENABLE_GESTURE_BRAKE and tracker.is_fist(hands[-1])
                if args.input_mode == "gamepad":
                    controller.update(
                        last_state.smoothed_angle,
                        hands_detected=True,
                        braking=braking,
                    )
                else:
                    controller.update(
                        last_state.direction,
                        hands_detected=True,
                        braking=braking,
                    )
                status_message = "Brake gesture active" if braking else "Tracking"

            ui.draw(
                frame=frame,
                hands=hands,
                state=last_state if steering_points is not None else None,
                fps=fps,
                pressed_keys=controller.pressed_keys,
                calibrated=calculator.is_calibrated,
                message=status_message,
            )

            cv2.imshow(WINDOW_NAME, frame)
            key = cv2.waitKey(1) & 0xFF

            if key in (ord("q"), 27):
                break

            if key == ord("c") and last_state is not None:
                calculator.calibrate(last_state.raw_angle)
                status_message = "Calibrated"

            if key == ord("r"):
                calculator.reset_calibration()
                status_message = "Calibration reset"

    except KeyboardInterrupt:
        print("\nStopped by user.")
    finally:
        controller.release_all_keys()
        tracker.close()
        cap.release()
        cv2.destroyAllWindows()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
