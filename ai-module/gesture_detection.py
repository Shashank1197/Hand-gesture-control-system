import os
import time
import urllib.request
import cv2
import joblib
import requests
import mediapipe as mp
import numpy as np

from utils.gesture_utils import rule_based_gesture, landmarks_to_vector, GESTURES
from utils.system_controller import apply_system_action

API_URL = os.getenv("BACKEND_API_URL", "http://localhost:5000/gesture")
MODEL_PATH = os.getenv("MODEL_PATH", "models/gesture_model.pkl")
TASK_MODEL_PATH = os.getenv("HAND_LANDMARKER_TASK", "models/hand_landmarker.task")
TASK_MODEL_URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"

HAS_SOLUTIONS = hasattr(mp, "solutions")
if HAS_SOLUTIONS:
    mp_hands = mp.solutions.hands
    mp_drawing = mp.solutions.drawing_utils
else:
    mp_hands = None
    mp_drawing = None


class DummyContext:
    def __init__(self, obj):
        self.obj = obj

    def __enter__(self):
        return self.obj

    def __exit__(self, exc_type, exc_val, exc_tb):
        close_fn = getattr(self.obj, "close", None)
        if callable(close_fn):
            close_fn()
        return False


class HandLandmarksCompat:
    def __init__(self, landmarks):
        self.landmark = landmarks


def load_model():
    if os.path.exists(MODEL_PATH):
        return joblib.load(MODEL_PATH)
    return None


def ensure_task_model():
    os.makedirs(os.path.dirname(TASK_MODEL_PATH), exist_ok=True)
    if not os.path.exists(TASK_MODEL_PATH):
        print(f"Downloading hand-landmarker model to {TASK_MODEL_PATH} ...")
        urllib.request.urlretrieve(TASK_MODEL_URL, TASK_MODEL_PATH)


def create_task_detector():
    from mediapipe.tasks import python as mp_python
    from mediapipe.tasks.python import vision

    ensure_task_model()
    base_options = mp_python.BaseOptions(model_asset_path=TASK_MODEL_PATH)
    options = vision.HandLandmarkerOptions(base_options=base_options, num_hands=1)
    return vision.HandLandmarker.create_from_options(options)


def send_event(gesture, confidence, response_time):
    payload = {
        "gesture": gesture,
        "confidence": confidence,
        "responseTime": response_time,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    }
    try:
        requests.post(API_URL, json=payload, timeout=0.35)
    except requests.RequestException:
        pass


def predict_gesture(model, hand_landmarks):
    if model is None:
        return None, None
    vector = landmarks_to_vector(hand_landmarks).reshape(1, -1)
    pred = model.predict(vector)[0]
    if hasattr(model, "predict_proba"):
        confidence = float(np.max(model.predict_proba(vector)))
    else:
        confidence = 0.8
    return pred, confidence


def main():
    model = load_model()
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("ERROR: Webcam not accessible. Close other camera apps and allow camera permission for VS Code/Python.")
        return

    print("Webcam started. Press 'q' in the video window to quit.")
    detector_context = (
        mp_hands.Hands(
            model_complexity=0,
            min_detection_confidence=0.65,
            min_tracking_confidence=0.65,
            max_num_hands=1
        )
        if HAS_SOLUTIONS
        else DummyContext(create_task_detector())
    )

    with detector_context as hands:
        while True:
            start_time = time.time()
            success, frame = cap.read()
            if not success:
                print("WARNING: Failed to read webcam frame.")
                continue

            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            detected_gesture = GESTURES["UNKNOWN"]
            confidence = 0.5
            action_message = "No action"
            hand_landmarks = None

            if HAS_SOLUTIONS:
                results = hands.process(rgb)
                if results.multi_hand_landmarks:
                    hand_landmarks = results.multi_hand_landmarks[0]
                    mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            else:
                mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
                result = hands.detect(mp_image)
                if result.hand_landmarks:
                    raw = result.hand_landmarks[0]
                    hand_landmarks = HandLandmarksCompat(raw)
                    for point in raw:
                        x = int(point.x * frame.shape[1])
                        y = int(point.y * frame.shape[0])
                        cv2.circle(frame, (x, y), 4, (0, 255, 0), -1)

            if hand_landmarks is not None:
                rule_name, rule_conf = rule_based_gesture(hand_landmarks)
                detected_gesture, confidence = rule_name, rule_conf

                ml_pred, ml_conf = predict_gesture(model, hand_landmarks)
                if ml_pred and ml_conf and ml_conf > confidence:
                    detected_gesture, confidence = ml_pred, ml_conf

                action_message = apply_system_action(detected_gesture, hand_landmarks)
                response_time = int((time.time() - start_time) * 1000)
                send_event(detected_gesture, round(float(confidence), 4), response_time)

            cv2.putText(frame, f"{detected_gesture} | {action_message}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 0), 2)
            cv2.putText(frame, f"Confidence: {confidence:.2f}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 0), 2)

            cv2.imshow("Hand Gesture Smart System", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
