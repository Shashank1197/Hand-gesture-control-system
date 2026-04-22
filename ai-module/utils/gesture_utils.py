import math
import numpy as np

GESTURES = {
    "PAUSE": "Pause",
    "VOLUME_UP": "Volume Up",
    "VOLUME_DOWN": "Volume Down",
    "BRIGHTNESS_UP": "Brightness Up",
    "BRIGHTNESS_DOWN": "Brightness Down",
    "CURSOR_MOVE": "Cursor Move",
    "CLICK": "Click",
    "UNKNOWN": "Unknown",
}


def distance(point_a, point_b):
    return math.sqrt((point_a.x - point_b.x) ** 2 + (point_a.y - point_b.y) ** 2)


def landmarks_to_vector(hand_landmarks):
    values = []
    for lm in hand_landmarks.landmark:
        values.extend([lm.x, lm.y, lm.z])
    return np.array(values, dtype=np.float32)


def is_finger_up(hand_landmarks, tip_idx, pip_idx):
    tip = hand_landmarks.landmark[tip_idx]
    pip = hand_landmarks.landmark[pip_idx]
    return tip.y < pip.y


def rule_based_gesture(hand_landmarks):
    thumb_tip = hand_landmarks.landmark[4]
    thumb_ip = hand_landmarks.landmark[3]
    index_tip = hand_landmarks.landmark[8]

    index_up = is_finger_up(hand_landmarks, 8, 6)
    middle_up = is_finger_up(hand_landmarks, 12, 10)
    ring_up = is_finger_up(hand_landmarks, 16, 14)
    pinky_up = is_finger_up(hand_landmarks, 20, 18)
    thumb_up = thumb_tip.y < thumb_ip.y
    thumb_down = thumb_tip.y > thumb_ip.y

    all_up = index_up and middle_up and ring_up and pinky_up
    fist = not index_up and not middle_up and not ring_up and not pinky_up
    only_thumb_extended = not index_up and not middle_up and not ring_up and not pinky_up
    pinch = distance(thumb_tip, index_tip) < 0.05

    if pinch:
        return GESTURES["CLICK"], 0.92
    if all_up:
        return GESTURES["PAUSE"], 0.88
    if only_thumb_extended and thumb_up:
        return GESTURES["BRIGHTNESS_UP"], 0.9
    if only_thumb_extended and thumb_down:
        return GESTURES["BRIGHTNESS_DOWN"], 0.9
    if index_up and middle_up and not ring_up and not pinky_up:
        return GESTURES["VOLUME_UP"], 0.86
    if fist:
        return GESTURES["VOLUME_DOWN"], 0.85
    if index_up and not middle_up and not ring_up and not pinky_up:
        return GESTURES["CURSOR_MOVE"], 0.84

    return GESTURES["UNKNOWN"], 0.5
