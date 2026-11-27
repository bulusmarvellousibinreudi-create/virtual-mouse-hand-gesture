import time

try:
    import pyautogui
except Exception as exc:
    pyautogui = None
    _IMPORT_ERROR = exc

from config import (
    CLICK_COOLDOWN_MS,
    MIN_MOVE_PIXELS,
    MOVEMENT_SENSITIVITY,
    SCROLL_DEAD_ZONE,
    SCROLL_SENSITIVITY,
    SMOOTHING,
)


class MouseController:
    def __init__(self, sensitivity=MOVEMENT_SENSITIVITY, smoothing=SMOOTHING):
        if pyautogui is None:
            print(
                "WARNING: PyAutoGUI unavailable, mouse actions disabled:",
                _IMPORT_ERROR,
            )
            return
        self.sensitivity = sensitivity
        self.smoothing = smoothing
        self.x = 0
        self.y = 0
        self.started = False
        self.scroll_acc = 0.0
        self.last_click = {}
        pyautogui.PAUSE = 0.02

    def move_cursor(self, norm_x, norm_y, screen_w, screen_h):
        if pyautogui is None:
            return

        target_x = norm_x * screen_w * self.sensitivity
        target_x = max(0, min(screen_w - 1, target_x))
        target_y = norm_y * screen_h * self.sensitivity
        target_y = max(0, min(screen_h - 1, target_y))

        if not self.started:
            self.x, self.y = target_x, target_y
            self.started = True
            self._move()
            return

        step_x = (target_x - self.x) * self.smoothing
        step_y = (target_y - self.y) * self.smoothing
        if abs(step_x) < MIN_MOVE_PIXELS and abs(step_y) < MIN_MOVE_PIXELS:
            return

        self.x += step_x
        self.y += step_y
        self._move()

    def _move(self):
        try:
            pyautogui.moveTo(round(self.x), round(self.y))
        except Exception:
            pass

    def left_click(self):
        return self._click("left")

    def right_click(self):
        return self._click("right")

    def _click(self, button):
        if pyautogui is None:
            return False
        now = time.monotonic()
        if now - self.last_click.get(button, 0.0) < CLICK_COOLDOWN_MS / 1000.0:
            return False
        self.last_click[button] = now
        try:
            pyautogui.click(button=button)
            return True
        except Exception:
            return False

    def scroll(self, delta_y, sensitivity=SCROLL_SENSITIVITY):
        if pyautogui is None or abs(delta_y) < SCROLL_DEAD_ZONE:
            return

        self.scroll_acc += delta_y * sensitivity
        while self.scroll_acc >= 1.0:
            self._scroll(1)
            self.scroll_acc -= 1.0
        while self.scroll_acc <= -1.0:
            self._scroll(-1)
            self.scroll_acc += 1.0

    def _scroll(self, amount):
        try:
            pyautogui.scroll(amount)
        except Exception:
            pass

    def reset_scroll(self):
        self.scroll_acc = 0.0
