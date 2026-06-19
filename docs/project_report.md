# Project Report

## Title

Virtual Steering Wheel Using Hand Tracking

## Objective

The project converts hand movement captured by a webcam into keyboard controls for racing games. The game receives ordinary keyboard input, so it does not need direct webcam or steering-wheel support.

## Working Principle

The user holds both hands in front of the camera like a steering wheel. OpenCV captures video frames and mirrors them for a natural view. MediaPipe detects both hands and returns landmark coordinates. The program uses the wrist positions of the left and right hands to calculate the angle between them.

If the corrected angle is inside the dead zone, the direction is `STRAIGHT`. If it is below the left threshold, the direction is `LEFT`. If it is above the right threshold, the direction is `RIGHT`.

## Main Tools

OpenCV handles webcam input, frame display, drawing, and FPS visualization.

MediaPipe detects hand landmarks. The app mainly uses landmark `0`, the wrist, for basic steering. Additional landmarks are used for the optional fist braking gesture.

Python math functions calculate the steering angle using `atan2(dy, dx)`.

PyAutoGUI sends keyboard input such as `W`, `A`, `S`, and `D` to the active game window.

## Steering Logic

The app calculates:

```text
dx = right_x - left_x
dy = right_y - left_y
angle = atan2(dy, dx)
```

The default dead zone is from `-15` to `15` degrees. This prevents small hand shake from constantly changing direction.

## Calibration

Different users naturally hold their hands at different angles. Calibration stores the current raw angle as the center angle. Future angles are corrected with:

```text
corrected_angle = current_angle - center_angle
```

This lets the user hold a comfortable straight position.

## Smoothing

Hand tracking can jitter between frames. Smoothing blends the previous angle with the new angle:

```text
smooth_angle = 0.75 * previous_angle + 0.25 * current_angle
```

This makes steering more stable while keeping the response quick enough for simple racing games.

## Keyboard Control

When both hands are visible, the app can hold the accelerate key automatically. It presses only one steering direction at a time:

- `LEFT`: hold left key and release right key.
- `RIGHT`: hold right key and release left key.
- `STRAIGHT`: release left and right keys.

When hands disappear, all controlled keys are released.

## Advanced Features

- User-specific steering calibration.
- Smoothed steering angle for less jitter.
- Gesture-based braking using finger curl estimation.
- Configurable WASD and arrow-key control profiles.
- On-screen dashboard for demo and debugging.
- Safe shutdown that releases all keys.

## Conclusion

The project demonstrates computer vision, real-time input processing, angle calculation, keyboard automation, and safety handling in one practical application. It can be extended with analog controller output, telemetry logging, or additional gesture controls.
