# Setup Guide

## Requirements

- Python 3.10 or newer.
- A working webcam.
- A keyboard-controlled racing game or browser racing game.
- Windows, macOS, or Linux with permission for webcam access.
- On Windows games, PyDirectInput is used first because many games ignore standard PyAutoGUI key events.
- Analog gamepad mode uses `vgamepad` to create a virtual Xbox 360 controller on Windows.

## Installation

Create and activate a virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run

Start in safe preview mode first:

```bash
python main.py --dry-run
```

When tracking looks stable, open your game window and run:

```bash
python main.py
```

After the dashboard appears, focus the game window before driving. Keyboard events go to the foreground window.

For games with variable steering input, such as Forza, use gamepad mode:

```bash
python main.py --input-mode gamepad
```

The virtual controller maps steering to the left stick, automatic acceleration to the right trigger, and the brake gesture to the left trigger. If Windows asks to install the ViGEmBus driver while installing `vgamepad`, allow it so games can see the virtual controller.

Adjust analog sensitivity with:

```bash
python main.py --input-mode gamepad --steering-max-angle 35
```

A lower angle reaches full steering sooner. A higher angle gives finer control around center.

## Calibration

Hold your hands naturally in the straight driving position and press `C`. The current angle becomes the neutral center angle. Press `R` to clear calibration.

## Profiles

Use WASD controls:

```bash
python main.py --profile wasd
```

Use arrow-key controls:

```bash
python main.py --profile arrows
```

## Safety

The app releases all controlled keys when:

- Fewer than two hands are detected.
- You press `Q` or `Esc`.
- The program receives `Ctrl+C`.
- The webcam stops returning frames.

If a key ever appears stuck, focus the terminal and stop the program with `Ctrl+C`.
