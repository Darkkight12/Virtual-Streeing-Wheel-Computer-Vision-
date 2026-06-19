# Virtual Steering Wheel

Virtual Steering Wheel lets you steer keyboard-based racing games with both hands in front of a webcam. OpenCV reads the camera, MediaPipe finds both hands, the app calculates the angle between your wrists, and PyAutoGUI sends normal keyboard input to the active game window.

## Features

- Webcam hand tracking with MediaPipe.
- Steering angle calculation with smoothing and calibration.
- Configurable WASD and arrow-key game profiles.
- Automatic acceleration while both hands are visible.
- Game-friendly keyboard output through PyDirectInput, with PyAutoGUI fallback.
- Analog virtual Xbox controller mode for games that support variable steering.
- Optional fist-based braking gesture.
- Safety release when hands disappear or the app closes.
- OpenCV dashboard with angle, direction, FPS, key state, and calibration status.

## Quick Start

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Use `--dry-run` to test tracking without pressing keys:

```bash
python main.py --dry-run
```

When driving, keep the game as the active window. The OpenCV dashboard can keep running in the background, but keyboard events are sent to whichever window currently has focus.

Use analog gamepad output for games like Forza:

```bash
python main.py --input-mode gamepad
```

In gamepad mode, your smoothed steering angle controls the virtual Xbox left stick. Acceleration uses the right trigger, and the brake gesture uses the left trigger.

Tune how quickly hand angle reaches full steering lock:

```bash
python main.py --input-mode gamepad --steering-max-angle 35
```

## Controls

- Hold both hands like a steering wheel.
- Press `C` to calibrate your natural straight position.
- Press `R` to reset calibration.
- Press `Q` or `Esc` to quit safely.

## Game Profiles

The default profile is WASD:

- `W`: accelerate
- `A`: steer left
- `D`: steer right
- `S`: brake

Use arrow keys instead:

```bash
python main.py --profile arrows
```

## Project Layout

```text
virtual-steering-wheel/
├── main.py
├── requirements.txt
├── README.md
├── .gitignore
├── src/
│   ├── hand_tracker.py
│   ├── steering_calculator.py
│   ├── keyboard_controller.py
│   ├── config.py
│   └── ui.py
├── assets/
│   └── steering_wheel.png
├── screenshots/
│   └── demo.png
├── docs/
│   ├── project_report.md
│   └── setup_guide.md
└── tests/
    └── test_angle.py
```
"# Virtual-Streeing-Wheel-Computer-Vision-" 
