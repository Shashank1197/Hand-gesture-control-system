import argparse
import cv2
import mediapipe as mp
import numpy as np

from utils.gesture_utils import landmarks_to_vector

mp_hands = mp.solutions.hands


def main():
    parser = argparse.ArgumentParser(description="Collect custom gesture samples")
    parser.add_argument("--label", required=True, help="Gesture class label")
    parser.add_argument("--samples", type=int, default=200, help="Number of samples to collect")
    parser.add_argument("--output", default="data/gesture_dataset.npz", help="Dataset output file")
    args = parser.parse_args()

    cap = cv2.VideoCapture(0)
    X, y = [], []

    with mp_hands.Hands(min_detection_confidence=0.6, min_tracking_confidence=0.6, max_num_hands=1) as hands:
        while cap.isOpened() and len(X) < args.samples:
            ret, frame = cap.read()
            if not ret:
                continue
            frame = cv2.flip(frame, 1)
            result = hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            if result.multi_hand_landmarks:
                vector = landmarks_to_vector(result.multi_hand_landmarks[0])
                X.append(vector)
                y.append(args.label)
                cv2.putText(frame, f"Collected: {len(X)}/{args.samples}", (10, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
            cv2.imshow("Collect Gesture Samples", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    cap.release()
    cv2.destroyAllWindows()

    X = np.array(X, dtype=np.float32)
    y = np.array(y)
    try:
        existing = np.load(args.output, allow_pickle=True)
        X = np.vstack([existing["X"], X])
        y = np.hstack([existing["y"], y])
    except Exception:
        pass

    np.savez(args.output, X=X, y=y)
    print(f"Saved {len(X)} total samples to {args.output}")


if __name__ == "__main__":
    main()
