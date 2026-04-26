"""
Backward-compatible launcher.
Existing commands like `python gesture_detection.py` still work.
"""

from main import main


if __name__ == "__main__":
    main()
