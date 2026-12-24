import pyautogui

pyautogui.PAUSE = 0


def run(event, keymap):
    key = keymap.get(event)
    if key:
        pyautogui.press(key)