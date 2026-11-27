import math

from config import (
    FINGER_EXTEND_ANGLE,
    GESTURE_STABLE_FRAMES,
    THUMB_EXTEND_ANGLE,
)

OPEN_PALM = "OPEN PALM"
CLOSED_FIST = "CLOSED FIST"
POINTING = "POINTING"
TWO_FINGERS = "TWO FINGERS"
NONE = "NO HAND DETECTED"
UNKNOWN = "UNKNOWN"


def angle_deg(a, b, c):
    ba_x = a[0] - b[0]
    ba_y = a[1] - b[1]
    bc_x = c[0] - b[0]
    bc_y = c[1] - b[1]
    len_ba = math.hypot(ba_x, ba_y)
    len_bc = math.hypot(bc_x, bc_y)
    if len_ba == 0.0 or len_bc == 0.0:
        return 0.0
    cos_val = (ba_x * bc_x + ba_y * bc_y) / (len_ba * len_bc)
    cos_val = max(-1.0, min(1.0, cos_val))
    return math.degrees(math.acos(cos_val))


class GestureRecognizer:
    FINGERS = {
        "index": (5, 6, 7),
        "middle": (9, 10, 11),
        "ring": (13, 14, 15),
        "pinky": (17, 18, 19),
    }
    THUMB = (2, 3, 4)
    WRIST = 0
    MIDDLE_MCP = 9

    def finger_states(self, landmarks):
        states = {}
        for name, (mcp_idx, pip_idx, dip_idx) in self.FINGERS.items():
            angle = angle_deg(
                landmarks[mcp_idx], landmarks[pip_idx], landmarks[dip_idx]
            )
            states[name] = angle > FINGER_EXTEND_ANGLE

        thumb_mcp, thumb_ip, thumb_tip = self.THUMB
        thumb_angle = angle_deg(
            landmarks[thumb_mcp], landmarks[thumb_ip], landmarks[thumb_tip]
        )
        tip_dist = math.dist(landmarks[thumb_tip], landmarks[self.MIDDLE_MCP])
        ip_dist = math.dist(landmarks[thumb_ip], landmarks[self.MIDDLE_MCP])
        states["thumb"] = (
            thumb_angle > THUMB_EXTEND_ANGLE and tip_dist > ip_dist
        )
        return states

    def classify(self, landmarks):
        if landmarks is None or len(landmarks) < 21:
            return NONE

        extended = [
            name
            for name, is_extended in self.finger_states(landmarks).items()
            if is_extended
        ]
        count = len(extended)

        if count == 5:
            return OPEN_PALM
        if count == 0:
            return CLOSED_FIST
        if extended == ["index"]:
            return POINTING
        if extended == ["index", "middle"]:
            return TWO_FINGERS
        return UNKNOWN


class GestureStabilizer:
    def __init__(self, min_frames=GESTURE_STABLE_FRAMES):
        self.min_frames = min_frames
        self.stable = NONE
        self.candidate = None
        self.count = 0

    def update(self, gesture):
        if gesture == UNKNOWN:
            return self.stable
        if gesture == self.stable:
            self.candidate = None
            self.count = 0
            return self.stable
        if gesture == self.candidate:
            self.count += 1
            if self.count >= self.min_frames:
                self.stable = gesture
                self.candidate = None
                self.count = 0
            return self.stable
        self.candidate = gesture
        self.count = 1
        return self.stable
