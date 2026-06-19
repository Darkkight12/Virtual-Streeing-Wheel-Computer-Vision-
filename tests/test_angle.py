import unittest

from src.steering_calculator import Direction, SteeringCalculator


class SteeringCalculatorTests(unittest.TestCase):
    def test_level_hands_have_zero_angle(self):
        angle = SteeringCalculator.calculate_angle((100, 200), (500, 200))
        self.assertAlmostEqual(angle, 0.0)

    def test_right_hand_lower_is_positive_in_screen_coordinates(self):
        angle = SteeringCalculator.calculate_angle((100, 200), (500, 400))
        self.assertGreater(angle, 0.0)

    def test_right_hand_higher_is_negative_in_screen_coordinates(self):
        angle = SteeringCalculator.calculate_angle((100, 400), (500, 200))
        self.assertLess(angle, 0.0)

    def test_direction_uses_dead_zone(self):
        self.assertEqual(
            SteeringCalculator.direction_from_angle(-20.0),
            Direction.LEFT,
        )
        self.assertEqual(
            SteeringCalculator.direction_from_angle(20.0),
            Direction.RIGHT,
        )
        self.assertEqual(
            SteeringCalculator.direction_from_angle(5.0),
            Direction.STRAIGHT,
        )

    def test_calibration_sets_current_angle_as_center(self):
        calculator = SteeringCalculator(smoothing_factor=0.0)
        raw_angle = SteeringCalculator.calculate_angle((100, 200), (500, 240))

        calculator.calibrate(raw_angle)
        state = calculator.update((100, 200), (500, 240))

        self.assertAlmostEqual(state.corrected_angle, 0.0)
        self.assertEqual(state.direction, Direction.STRAIGHT)

    def test_smoothing_blends_previous_and_current_angle(self):
        calculator = SteeringCalculator(smoothing_factor=0.5)
        first_state = calculator.update((100, 200), (500, 200))
        second_state = calculator.update((100, 200), (500, 600))
        raw_second_angle = SteeringCalculator.calculate_angle((100, 200), (500, 600))

        self.assertAlmostEqual(first_state.smoothed_angle, 0.0)
        self.assertAlmostEqual(second_state.smoothed_angle, raw_second_angle * 0.5)


if __name__ == "__main__":
    unittest.main()
