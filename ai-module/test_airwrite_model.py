import argparse

import cv2
import numpy as np

from airwrite_recognizer import AirWriteRecognizer


def create_synthetic_test_image(char):
    canvas = np.zeros((300, 300, 3), dtype=np.uint8)
    cv2.putText(canvas, char, (70, 220), cv2.FONT_HERSHEY_SIMPLEX, 6, (255, 255, 255), 12, cv2.LINE_AA)
    return canvas


def main():
    parser = argparse.ArgumentParser(description="Quick test for air-writing model prediction.")
    parser.add_argument("--char", default="8", help="Synthetic character to render for test image")
    parser.add_argument("--model", default="models/airwrite_model.h5", help="Model path")
    args = parser.parse_args()

    recognizer = AirWriteRecognizer(model_path=args.model)
    canvas = create_synthetic_test_image(args.char)
    label, confidence, processed = recognizer.recognize(canvas)

    if processed is None:
        print("No strokes detected in test image.")
        return

    print(f"Input synthetic character: {args.char}")
    print(f"Predicted: {label}, confidence: {confidence:.4f}")


if __name__ == "__main__":
    main()
