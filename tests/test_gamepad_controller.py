import unittest

from src.gamepad_controller import GamepadController


class FakeGamepadBackend:
    def __init__(self):
        self.events = []

    def left_joystick_float(self, x_value_float, y_value_float):
        self.events.append(("stick", x_value_float, y_value_float))

    def left_trigger_float(self, value_float):
        self.events.append(("left_trigger", value_float))

    def right_trigger_float(self, value_float):
        self.events.append(("right_trigger", value_float))

    def update(self):
        self.events.append(("update",))


class GamepadControllerTests(unittest.TestCase):
    def test_angle_maps_to_left_stick_float(self):
        backend = FakeGamepadBackend()
        controller = GamepadController(
            backend=backend,
            steering_max_angle=45.0,
            steering_deadzone=0.0,
        )

        controller.update(22.5, hands_detected=True)

        self.assertEqual(
            backend.events,
            [
                ("stick", 0.5, 0.0),
                ("right_trigger", 1.0),
                ("left_trigger", 0.0),
                ("update",),
            ],
        )
        self.assertEqual(tuple(controller.pressed_keys), ("LX +0.50", "RT 1.00"))

    def test_angle_is_clipped_to_full_stick_range(self):
        backend = FakeGamepadBackend()
        controller = GamepadController(backend=backend, steering_max_angle=45.0)

        controller.update(-90.0, hands_detected=True)

        self.assertEqual(backend.events[0], ("stick", -1.0, 0.0))

    def test_deadzone_centers_small_steering_values(self):
        backend = FakeGamepadBackend()
        controller = GamepadController(
            backend=backend,
            steering_max_angle=45.0,
            steering_deadzone=0.1,
        )

        controller.update(2.0, hands_detected=True)

        self.assertEqual(backend.events[0], ("stick", 0.0, 0.0))

    def test_braking_uses_left_trigger_and_releases_accelerate(self):
        backend = FakeGamepadBackend()
        controller = GamepadController(backend=backend)

        controller.update(0.0, hands_detected=True, braking=True)

        self.assertEqual(
            backend.events,
            [
                ("stick", 0.0, 0.0),
                ("right_trigger", 0.0),
                ("left_trigger", 1.0),
                ("update",),
            ],
        )
        self.assertEqual(tuple(controller.pressed_keys), ("LT 1.00",))

    def test_losing_hands_resets_virtual_gamepad_report(self):
        backend = FakeGamepadBackend()
        controller = GamepadController(backend=backend)

        controller.update(30.0, hands_detected=True)
        controller.update(30.0, hands_detected=False)

        self.assertEqual(
            backend.events[-4:],
            [
                ("stick", 0.0, 0.0),
                ("right_trigger", 0.0),
                ("left_trigger", 0.0),
                ("update",),
            ],
        )
        self.assertEqual(tuple(controller.pressed_keys), ())

    def test_dry_run_tracks_analog_controls_without_backend(self):
        controller = GamepadController(enabled=False)

        controller.update(-22.5, hands_detected=True)

        self.assertEqual(controller.backend_name, "disabled")
        self.assertEqual(tuple(controller.pressed_keys), ("LX -0.50", "RT 1.00"))


if __name__ == "__main__":
    unittest.main()
