import os
import time

import joblib
import numpy as np
import requests

from utils.gesture_utils import GESTURES, landmarks_to_vector, rule_based_gesture
from utils.system_controller import apply_system_action


class GestureController:
    """Handles existing gesture recognition + system actions."""

    def __init__(self):
        self.api_url = os.getenv("BACKEND_API_URL", "http://localhost:5000/gesture")
        self.model_path = os.getenv("MODEL_PATH", "models/gesture_model.pkl")
        self.model = self._load_model()

    def _load_model(self):
        if os.path.exists(self.model_path):
            return joblib.load(self.model_path)
        return None

    def _predict_ml(self, hand_landmarks):
        if self.model is None:
            return None, None
        vector = landmarks_to_vector(hand_landmarks).reshape(1, -1)
        pred = self.model.predict(vector)[0]
        if hasattr(self.model, "predict_proba"):
            confidence = float(np.max(self.model.predict_proba(vector)))
        else:
            confidence = 0.8
        return pred, confidence

    def _send_event(self, gesture, confidence, response_time):
        payload = {
            "gesture": gesture,
            "confidence": confidence,
            "responseTime": response_time,
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        try:
            requests.post(self.api_url, json=payload, timeout=0.35)
        except requests.RequestException:
            pass

    def handle(self, hand_landmarks, start_time):
        """Return gesture mode state dictionary for overlay rendering."""
        detected_gesture = GESTURES["UNKNOWN"]
        confidence = 0.5
        action_message = "No action"

        if hand_landmarks is not None:
            rule_name, rule_conf = rule_based_gesture(hand_landmarks)
            detected_gesture, confidence = rule_name, rule_conf

            ml_pred, ml_conf = self._predict_ml(hand_landmarks)
            if ml_pred and ml_conf and ml_conf > confidence:
                detected_gesture, confidence = ml_pred, ml_conf

            action_message = apply_system_action(detected_gesture, hand_landmarks)
            response_time = int((time.time() - start_time) * 1000)
            self._send_event(detected_gesture, round(float(confidence), 4), response_time)

        return {
            "gesture": detected_gesture,
            "confidence": confidence,
            "action_message": action_message,
        }
