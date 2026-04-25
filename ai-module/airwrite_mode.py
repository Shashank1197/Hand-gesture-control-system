import time
from collections import deque

import cv2
import numpy as np

from airwrite_recognizer import AirWriteRecognizer
from utils.gesture_utils import rule_based_gesture


class AirWriteMode:
    """Tracks fingertip path and triggers recognition from canvas drawings."""

    def __init__(self, frame_width=640, frame_height=480):
        self.frame_width = frame_width
        self.frame_height = frame_height
        self.canvas = np.zeros((frame_height, frame_width, 3), dtype=np.uint8)
        self.points = []
        self.smooth_window = deque(maxlen=5)
        self.is_drawing = False
        self.last_prediction = ""
        self.last_confidence = 0.0
        self.open_palm_start = None
        self.last_predict_time = 0.0
        self.predict_cooldown_sec = 0.8
        self.fist_start_time = None
        self.fist_hold_sec = 0.18
        self.recognizer = AirWriteRecognizer()

    def reset_canvas(self):
        self.canvas = np.zeros((self.frame_height, self.frame_width, 3), dtype=np.uint8)
        self.points.clear()
        self.smooth_window.clear()
        self.is_drawing = False

    def _smooth_point(self, x, y):
        self.smooth_window.append((x, y))
        sx = int(np.mean([p[0] for p in self.smooth_window]))
        sy = int(np.mean([p[1] for p in self.smooth_window]))
        return sx, sy

    def _draw_stroke(self, point):
        self.points.append(point)
        if len(self.points) >= 2:
            cv2.line(self.canvas, self.points[-2], self.points[-1], (255, 255, 255), 8)

    @staticmethod
    def _is_fist(hand_landmarks):
        """
        Tolerant fist detector for Air-Writing:
        - all finger tips are below their PIP joints (in image coordinates)
        - and all tips are relatively close to the wrist
        """
        lm = hand_landmarks.landmark
        wrist = lm[0]
        tip_pip_pairs = [(8, 6), (12, 10), (16, 14), (20, 18)]

        folded_fingers = 0
        close_to_wrist = 0
        for tip_idx, pip_idx in tip_pip_pairs:
            tip = lm[tip_idx]
            pip = lm[pip_idx]
            if tip.y > pip.y - 0.01:
                folded_fingers += 1
            if abs(tip.x - wrist.x) < 0.20 and abs(tip.y - wrist.y) < 0.24:
                close_to_wrist += 1
        return folded_fingers >= 3 and close_to_wrist >= 3

    def update(self, hand_landmarks):
        """
        Interaction logic:
        - index finger gesture -> draw
        - fist -> finish + recognize
        - open palm for 1 second -> clear canvas
        """
        if hand_landmarks is None:
            self.is_drawing = False
            self.open_palm_start = None
            return None

        gesture, _ = rule_based_gesture(hand_landmarks)
        index_tip = hand_landmarks.landmark[8]
        x = int(index_tip.x * self.frame_width)
        y = int(index_tip.y * self.frame_height)
        sx, sy = self._smooth_point(x, y)

        if gesture == "Cursor Move":
            self.is_drawing = True
            self._draw_stroke((sx, sy))
        else:
            self.is_drawing = False

        recognized_text = None
        fist_detected = self._is_fist(hand_landmarks) or gesture == "Volume Down"
        if fist_detected:
            if self.fist_start_time is None:
                self.fist_start_time = time.time()

            now = time.time()
            if now - self.fist_start_time < self.fist_hold_sec:
                return None
            if now - self.last_predict_time < self.predict_cooldown_sec:
                return None
            if np.count_nonzero(self.canvas) > 0:
                label, conf, _ = self.recognizer.recognize(self.canvas)
                if label is not None:
                    self.last_prediction = label
                    self.last_confidence = conf
                    print(f"[AirWrite] Predicted: {label} (confidence={conf:.3f})")
                    self.recognizer.type_text(label)
                    recognized_text = label
                    self.last_predict_time = now
            self.points.clear()
            self.smooth_window.clear()
            self.fist_start_time = None
        else:
            self.fist_start_time = None

        if gesture == "Pause":  # open palm
            if self.open_palm_start is None:
                self.open_palm_start = time.time()
            elif time.time() - self.open_palm_start >= 1.0:
                self.reset_canvas()
                self.open_palm_start = None
        else:
            self.open_palm_start = None

        return recognized_text

    def render(self, frame):
        overlay = cv2.addWeighted(frame, 0.7, self.canvas, 0.8, 0)
        cv2.putText(
            overlay,
            "AIR-WRITING: ON (index=draw, fist=recognize, open-palm=clear)",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 255),
            2,
        )
        cv2.putText(
            overlay,
            f"Last: {self.last_prediction or '-'} ({self.last_confidence:.2f})",
            (10, 60),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 0),
            2,
        )
        return overlay
