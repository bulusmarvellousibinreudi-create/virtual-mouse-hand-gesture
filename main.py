import sys
import threading
import time

import cv2

from config import (
    CAMERA_INDEX,
    FRAME_HEIGHT,
    FRAME_WIDTH,
    MOVEMENT_SENSITIVITY,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    SCROLL_SENSITIVITY,
    SHOW_WINDOW,
    WINDOW_NAME,
)
from gesture_recognition import (
    CLOSED_FIST,
    NONE,
    OPEN_PALM,
    POINTING,
    TWO_FINGERS,
    UNKNOWN,
    GestureRecognizer,
    GestureStabilizer,
)
from hand_detector import HandDetector
from mouse_controller import MouseController

ACTIONS = {
    OPEN_PALM: "MOVING CURSOR",
    CLOSED_FIST: "LEFT CLICK",
    POINTING: "RIGHT CLICK",
    TWO_FINGERS: "SCROLLING",
    NONE: "WAITING FOR HAND",
    UNKNOWN: "RECOGNISING",
}

PALM = 9
INDEX_TIP = 8
MIDDLE_TIP = 12

HEADER = (30, 30, 60)
WHITE = (255, 255, 255)
GREEN = (0, 220, 100)
GRAY = (200, 200, 200)
ORANGE = (0, 140, 255)
PANEL = (20, 24, 40)
TEXT = (230, 230, 230)


class VirtualMouse:
    def __init__(self):
        self.detector = HandDetector()
        self.recognizer = GestureRecognizer()
        self.stabilizer = GestureStabilizer()
        self.controller = MouseController(sensitivity=MOVEMENT_SENSITIVITY)
        self.paused = False
        self.last_gesture = NONE
        self.scroll_ref = None
        self.fps = 0.0
        self.fps_smoothed = 0.0

    def handle(self, gesture, landmarks):
        if self.paused or landmarks is None:
            return

        if gesture == OPEN_PALM:
            palm_x, palm_y = landmarks[PALM]
            norm_x = 1.0 - palm_x
            self.controller.move_cursor(
                norm_x, palm_y, SCREEN_WIDTH, SCREEN_HEIGHT
            )

        elif gesture == CLOSED_FIST:
            fist_started = self.last_gesture != CLOSED_FIST
            if fist_started and self.controller.left_click():
                print("Left click")

        elif gesture == POINTING:
            point_started = self.last_gesture != POINTING
            if point_started and self.controller.right_click():
                print("Right click")

        elif gesture == TWO_FINGERS:
            index_tip = landmarks[INDEX_TIP]
            middle_tip = landmarks[MIDDLE_TIP]
            ref = (
                (index_tip[0] + middle_tip[0]) / 2.0,
                (index_tip[1] + middle_tip[1]) / 2.0,
            )
            if self.scroll_ref is not None:
                self.controller.scroll(
                    self.scroll_ref[1] - ref[1], SCROLL_SENSITIVITY
                )
            self.scroll_ref = ref

    def draw_ui(self, frame, gesture, paused, detected):
        _, width = frame.shape[:2]
        action = ACTIONS.get(gesture, "IDLE")

        cv2.rectangle(frame, (0, 0), (width, 48), HEADER, -1)
        cv2.putText(
            frame,
            "VIRTUAL MOUSE  -  WEEK 1: HAND GESTURE CONTROL",
            (12, 32),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            WHITE,
            2,
            cv2.LINE_AA,
        )
        cv2.putText(
            frame,
            f"FPS: {self.fps:.1f}",
            (width - 130, 32),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            WHITE,
            1,
            cv2.LINE_AA,
        )

        y0 = 48
        cv2.rectangle(frame, (0, y0), (width, y0 + 52), PANEL, -1)
        if paused:
            label, color = f"{gesture}  -  PAUSED (MOUSE CONTROL OFF)", ORANGE
        else:
            label = f"{gesture}  -  {action}"
            color = GREEN if gesture not in (NONE, UNKNOWN) else GRAY
        cv2.putText(
            frame, label, (12, y0 + 34), cv2.FONT_HERSHEY_SIMPLEX,
            0.85, color, 2, cv2.LINE_AA,
        )

        lines = [
            f"Gesture : {gesture}",
            f"Action  : {action}",
            f"Hand    : {'DETECTED' if detected else 'NOT DETECTED'}",
            f"Status  : {'PAUSED' if paused else 'ACTIVE'}",
            "Controls: P = pause / resume     Q = quit",
        ]
        y = y0 + 68
        for text in lines:
            cv2.rectangle(frame, (12, y), (380, y + 28), PANEL, -1)
            cv2.putText(
                frame,
                text,
                (22, y + 19),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                TEXT,
                1,
                cv2.LINE_AA,
            )
            y += 36

    def stdin_listener(self, stop_event):
        for line in sys.stdin:
            cmd = line.strip().lower()
            if cmd == "p":
                self.paused = not self.paused
                print("PAUSED" if self.paused else "RESUMED")
            elif cmd == "q":
                stop_event.set()

    def run(self):
        mode = "window" if SHOW_WINDOW else "background"
        print(f"Virtual Mouse - Week 1  |  mode: {mode}")
        print(f"Screen: {SCREEN_WIDTH} x {SCREEN_HEIGHT}")
        if not SHOW_WINDOW:
            print("Type p + Enter to pause/resume, q + Enter to quit.")

        cap = cv2.VideoCapture(CAMERA_INDEX)
        if not cap.isOpened():
            print(f"ERROR: could not open webcam (index {CAMERA_INDEX}).")
            print("Check the camera or change CAMERA_INDEX in config.py.")
            return

        cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
        if SHOW_WINDOW:
            cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)

        stop_event = threading.Event()
        if not SHOW_WINDOW:
            listener = threading.Thread(
                target=self.stdin_listener,
                args=(stop_event,),
                daemon=True,
            )
            listener.start()

        last_time = time.perf_counter()
        try:
            while not stop_event.is_set():
                ok, frame = cap.read()
                if not ok:
                    print("WARNING: no frame from webcam, stopping.")
                    break

                frame = cv2.resize(frame, (FRAME_WIDTH, FRAME_HEIGHT))
                frame = cv2.flip(frame, 1)
                frame, landmarks = self.detector.detect(frame)

                raw = self.recognizer.classify(landmarks)
                gesture = self.stabilizer.update(raw)

                now = time.perf_counter()
                dt = now - last_time
                last_time = now
                if dt > 0:
                    instant = 1.0 / dt
                    if self.fps_smoothed == 0:
                        self.fps_smoothed = instant
                    else:
                        self.fps_smoothed = (
                            self.fps_smoothed * 0.9 + instant * 0.1
                        )
                    self.fps = self.fps_smoothed

                self.handle(gesture, landmarks)

                gesture_changed = gesture != self.last_gesture
                if gesture_changed and gesture not in (NONE, UNKNOWN):
                    print(f"Gesture: {gesture}")
                if gesture_changed and self.scroll_ref is not None:
                    self.scroll_ref = None
                    self.controller.reset_scroll()

                if SHOW_WINDOW:
                    self.draw_ui(
                        frame, gesture, self.paused, landmarks is not None
                    )
                    cv2.imshow(WINDOW_NAME, frame)
                    key = cv2.waitKey(1) & 0xFF
                    if key == ord("q"):
                        stop_event.set()
                    if key == ord("p"):
                        self.paused = not self.paused
                        print("PAUSED" if self.paused else "RESUMED")

                self.last_gesture = gesture

        except cv2.error:
            pass
        finally:
            cap.release()
            self.detector.close()
            if SHOW_WINDOW:
                cv2.destroyAllWindows()
            print("Webcam and MediaPipe resources released.")


if __name__ == "__main__":
    try:
        VirtualMouse().run()
    except KeyboardInterrupt:
        print("\nStopped by user.")
