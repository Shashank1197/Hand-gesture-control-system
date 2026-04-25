import os
import urllib.request

import cv2
import mediapipe as mp


TASK_MODEL_PATH = os.getenv("HAND_LANDMARKER_TASK", "models/hand_landmarker.task")
TASK_MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
    "hand_landmarker/float16/1/hand_landmarker.task"
)


class HandLandmarksCompat:
    """Expose `.landmark` so downstream gesture logic stays unchanged."""

    def __init__(self, landmarks):
        self.landmark = landmarks


def ensure_task_model():
    os.makedirs(os.path.dirname(TASK_MODEL_PATH), exist_ok=True)
    if not os.path.exists(TASK_MODEL_PATH):
        print(f"Downloading hand-landmarker model to {TASK_MODEL_PATH} ...")
        urllib.request.urlretrieve(TASK_MODEL_URL, TASK_MODEL_PATH)


def create_task_detector(max_num_hands):
    from mediapipe.tasks import python as mp_python
    from mediapipe.tasks.python import vision

    ensure_task_model()
    base_options = mp_python.BaseOptions(model_asset_path=TASK_MODEL_PATH)
    options = vision.HandLandmarkerOptions(base_options=base_options, num_hands=max_num_hands)
    return vision.HandLandmarker.create_from_options(options)


class HandTracker:
    """Tracks a single hand and returns landmarks for each frame."""

    def __init__(self, max_num_hands=1, min_detection_confidence=0.65, min_tracking_confidence=0.65):
        self.has_solutions = hasattr(mp, "solutions")
        self.mp_hands = mp.solutions.hands if self.has_solutions else None
        self.mp_drawing = mp.solutions.drawing_utils if self.has_solutions else None

        if self.has_solutions:
            self.hands = self.mp_hands.Hands(
                model_complexity=0,
                min_detection_confidence=min_detection_confidence,
                min_tracking_confidence=min_tracking_confidence,
                max_num_hands=max_num_hands,
            )
        else:
            self.hands = create_task_detector(max_num_hands=max_num_hands)

    def process(self, frame_bgr):
        """Return (annotated_frame, hand_landmarks or None)."""
        frame = frame_bgr.copy()
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        hand_landmarks = None

        if self.has_solutions:
            result = self.hands.process(rgb)
            if result.multi_hand_landmarks:
                hand_landmarks = result.multi_hand_landmarks[0]
                self.mp_drawing.draw_landmarks(frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)
        else:
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            result = self.hands.detect(mp_image)
            if result.hand_landmarks:
                raw = result.hand_landmarks[0]
                hand_landmarks = HandLandmarksCompat(raw)
                # Simple point rendering for task API mode.
                for point in raw:
                    x = int(point.x * frame.shape[1])
                    y = int(point.y * frame.shape[0])
                    cv2.circle(frame, (x, y), 4, (0, 255, 0), -1)

        return frame, hand_landmarks

    def close(self):
        close_fn = getattr(self.hands, "close", None)
        if callable(close_fn):
            close_fn()
