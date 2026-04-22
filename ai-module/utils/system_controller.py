try:
    import pyautogui
    pyautogui.FAILSAFE = False
    HAS_PYAUTOGUI = True
except Exception:
    pyautogui = None
    HAS_PYAUTOGUI = False


def apply_system_action(gesture_name, hand_landmarks=None):
    if not HAS_PYAUTOGUI:
        return "System control disabled (pyautogui missing)"

    if gesture_name == "Pause":
        return "Paused / idle mode"
    if gesture_name == "Volume Up":
        pyautogui.press("volumeup")
        return "Volume up"
    if gesture_name == "Volume Down":
        pyautogui.press("volumedown")
        return "Volume down"
    if gesture_name == "Cursor Move" and hand_landmarks is not None:
        index_tip = hand_landmarks.landmark[8]
        screen_w, screen_h = pyautogui.size()
        x = int(index_tip.x * screen_w)
        y = int(index_tip.y * screen_h)
        pyautogui.moveTo(x, y, duration=0.02)
        return f"Cursor moved to ({x}, {y})"
    if gesture_name == "Click":
        pyautogui.click()
        return "Mouse click"
    return "No action"
