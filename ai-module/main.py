import time

import cv2

from airwrite_mode import AirWriteMode
from gesture_controller import GestureController
from hand_tracking import HandTracker


def main():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("ERROR: Webcam not accessible. Close other camera apps and allow camera permission.")
        return

    ok, first_frame = cap.read()
    if not ok:
        print("ERROR: Failed to read first frame from webcam.")
        cap.release()
        return

    first_frame = cv2.flip(first_frame, 1)
    frame_h, frame_w = first_frame.shape[:2]

    tracker = HandTracker(max_num_hands=1)
    gesture_controller = GestureController()
    airwrite_mode = AirWriteMode(frame_width=frame_w, frame_height=frame_h)

    current_mode = "gesture"  # gesture | airwrite

    print("Controls:")
    print("- Press A: Air-Writing mode ON")
    print("- Press G: Gesture control mode ON")
    print("- Press ESC: Exit")

    try:
        while True:
            start_time = time.time()
            ret, frame = cap.read()
            if not ret:
                continue
            frame = cv2.flip(frame, 1)

            tracked_frame, hand_landmarks = tracker.process(frame)

            if current_mode == "gesture":
                state = gesture_controller.handle(hand_landmarks, start_time)
                cv2.putText(
                    tracked_frame,
                    "Air-Writing: OFF",
                    (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 0, 255),
                    2,
                )
                cv2.putText(
                    tracked_frame,
                    f"{state['gesture']} | {state['action_message']}",
                    (10, 60),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.65,
                    (0, 255, 0),
                    2,
                )
                cv2.putText(
                    tracked_frame,
                    f"Confidence: {state['confidence']:.2f}",
                    (10, 90),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.65,
                    (255, 255, 0),
                    2,
                )
                output_frame = tracked_frame
            else:
                airwrite_mode.update(hand_landmarks)
                output_frame = airwrite_mode.render(tracked_frame)
                cv2.putText(
                    output_frame,
                    "Air-Writing: ON",
                    (10, 90),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2,
                )

            cv2.putText(
                output_frame,
                "Keys: A=AirWrite  G=Gesture  ESC=Exit",
                (10, frame_h - 15),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (200, 200, 200),
                2,
            )

            cv2.imshow("Hand Gesture Smart System", output_frame)
            key = cv2.waitKey(1) & 0xFF

            if key == ord("a"):
                current_mode = "airwrite"
            elif key == ord("g"):
                current_mode = "gesture"
            elif key == 27:  # ESC
                break

    finally:
        tracker.close()
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
