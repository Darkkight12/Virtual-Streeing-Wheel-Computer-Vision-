import unittest

from src.config import GAME_PROFILES
from src.keyboard_controller import KeyboardController
from src.steering_calculator import Direction


class FakeKeyboardBackend:
    def __init__(self):
        self.events = []

    def keyDown(self, key):
        self.events.append(("down", key))

    def keyUp(self, key):
        self.events.append(("up", key))


class KeyboardControllerTests(unittest.TestCase):
    def test_turning_left_presses_accelerate_and_left(self):
        backend = FakeKeyboardBackend()
        controller = KeyboardController(GAME_PROFILES["wasd"], backend=backend)

        controller.update(Direction.LEFT, hands_detected=True)

        self.assertEqual(backend.events, [("down", "w"), ("down", "a")])
        self.assertEqual(tuple(controller.pressed_keys), ("a", "w"))

    def test_direction_change_releases_previous_turn_key(self):
        backend = FakeKeyboardBackend()
        controller = KeyboardController(GAME_PROFILES["wasd"], backend=backend)

        controller.update(Direction.LEFT, hands_detected=True)
        controller.update(Direction.RIGHT, hands_detected=True)

        self.assertEqual(
            backend.events,
            [("down", "w"), ("down", "a"), ("up", "a"), ("down", "d")],
        )
        self.assertEqual(tuple(controller.pressed_keys), ("d", "w"))

    def test_braking_releases_accelerate_and_presses_brake(self):
        backend = FakeKeyboardBackend()
        controller = KeyboardController(GAME_PROFILES["wasd"], backend=backend)

        controller.update(Direction.STRAIGHT, hands_detected=True)
        controller.update(Direction.STRAIGHT, hands_detected=True, braking=True)

        self.assertEqual(backend.events, [("down", "w"), ("up", "w"), ("down", "s")])
        self.assertEqual(tuple(controller.pressed_keys), ("s",))

    def test_losing_hands_releases_all_pressed_keys(self):
        backend = FakeKeyboardBackend()
        controller = KeyboardController(GAME_PROFILES["wasd"], backend=backend)

        controller.update(Direction.RIGHT, hands_detected=True)
        controller.update(Direction.RIGHT, hands_detected=False)

        self.assertEqual(
            backend.events,
            [("down", "w"), ("down", "d"), ("up", "d"), ("up", "w")],
        )
        self.assertEqual(tuple(controller.pressed_keys), ())

    def test_dry_run_tracks_keys_without_backend(self):
        controller = KeyboardController(GAME_PROFILES["wasd"], enabled=False)

        controller.update(Direction.LEFT, hands_detected=True)

        self.assertEqual(controller.backend_name, "disabled")
        self.assertEqual(tuple(controller.pressed_keys), ("a", "w"))


if __name__ == "__main__":
    unittest.main()
