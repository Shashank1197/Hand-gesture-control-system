try:
    import pyautogui
    pyautogui.FAILSAFE = False
    HAS_PYAUTOGUI = True
except Exception:
    pyautogui = None
    HAS_PYAUTOGUI = False

import platform
import subprocess


def _change_brightness(delta):
    if platform.system().lower() != "windows":
        return False
    query_cmd = (
        "Get-CimInstance -Namespace root/WMI -ClassName WmiMonitorBrightness "
        "| Select-Object -First 1 -ExpandProperty CurrentBrightness"
    )
    set_cmd_template = (
        "(Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightnessMethods)"
        ".WmiSetBrightness(1,{level})"
    )
    try:
        current = subprocess.check_output(
            ["powershell", "-NoProfile", "-Command", query_cmd],
            text=True
        ).strip()
        if not current:
            return False
        current_level = int(float(current))
        next_level = max(0, min(100, current_level + delta))
        subprocess.run(
            ["powershell", "-NoProfile", "-Command", set_cmd_template.format(level=next_level)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        return True
    except Exception:
        return False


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
    if gesture_name == "Brightness Up":
        if _change_brightness(10):
            return "Brightness up"
        return "Brightness up unavailable"
    if gesture_name == "Brightness Down":
        if _change_brightness(-10):
            return "Brightness down"
        return "Brightness down unavailable"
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
