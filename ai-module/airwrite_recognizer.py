import cv2
import numpy as np

from airwrite_model import AirWriteModelManager

try:
    import pyautogui

    pyautogui.FAILSAFE = False
    HAS_PYAUTOGUI = True
except Exception:
    HAS_PYAUTOGUI = False
    pyautogui = None


class AirWriteRecognizer:
    """Preprocesses drawing canvas and predicts the drawn character."""

    def __init__(self, model_path="models/airwrite_model.h5"):
        self.model_manager = AirWriteModelManager(model_path=model_path)

    @staticmethod
    def preprocess_canvas(canvas_bgr):
        """
        Preprocessing pipeline:
        - grayscale
        - threshold
        - crop bounding box around drawing
        - resize to 28x28
        - normalize to [0,1]
        """
        gray = cv2.cvtColor(canvas_bgr, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 20, 255, cv2.THRESH_BINARY)

        ys, xs = np.where(binary > 0)
        if len(xs) == 0 or len(ys) == 0:
            return None

        x1, x2 = max(0, xs.min() - 10), min(binary.shape[1] - 1, xs.max() + 10)
        y1, y2 = max(0, ys.min() - 10), min(binary.shape[0] - 1, ys.max() + 10)
        cropped = binary[y1 : y2 + 1, x1 : x2 + 1]

        # Preserve aspect ratio and center on square canvas before 28x28 resize.
        h, w = cropped.shape
        side = max(h, w) + 20
        square = np.zeros((side, side), dtype=np.uint8)
        y_off = (side - h) // 2
        x_off = (side - w) // 2
        square[y_off : y_off + h, x_off : x_off + w] = cropped

        resized = cv2.resize(square, (28, 28), interpolation=cv2.INTER_AREA)
        normalized = resized.astype("float32") / 255.0
        return normalized

    def recognize(self, canvas_bgr):
        processed = self.preprocess_canvas(canvas_bgr)
        if processed is None:
            return None, 0.0, None
        label, confidence = self.model_manager.predict(processed)
        return label, confidence, processed

    @staticmethod
    def type_text(text):
        if HAS_PYAUTOGUI and text:
            pyautogui.write(text)
