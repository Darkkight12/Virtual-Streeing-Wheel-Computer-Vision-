CAMERA_INDEX = 0
FRAME_WIDTH = 1280
FRAME_HEIGHT = 720
WINDOW_NAME = "Virtual Steering Wheel"

LEFT_THRESHOLD = -15.0
RIGHT_THRESHOLD = 15.0
SMOOTHING_FACTOR = 0.75

AUTO_ACCELERATE = True
ENABLE_GESTURE_BRAKE = True
DEFAULT_PROFILE = "wasd"
DEFAULT_INPUT_MODE = "keyboard"

GAMEPAD_STEERING_MAX_ANGLE = 45.0
GAMEPAD_STEERING_DEADZONE = 0.03

GAME_PROFILES = {
    "wasd": {
        "accelerate": "w",
        "brake": "s",
        "left": "a",
        "right": "d",
    },
    "arrows": {
        "accelerate": "up",
        "brake": "down",
        "left": "left",
        "right": "right",
    },
}

UI_PANEL_COLOR = (24, 28, 36)
UI_TEXT_COLOR = (245, 247, 250)
UI_ACCENT_COLOR = (47, 185, 126)
UI_WARNING_COLOR = (48, 131, 255)
