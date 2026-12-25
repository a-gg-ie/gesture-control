# Gesture Controller

![tests](https://github.com/a-gg-ie/gesture-control/actions/workflows/tests.yml/badge.svg)

Control slides, media playback, and volume with hand gestures through your webcam. No extra hardware needed.

![demo](docs/demo.gif)

## Gestures

| Gesture | Action |
|---|---|
| Open palm, swipe left or right | Previous / next slide |
| Two fingers (index + middle), hold 0.6s | Play / pause |
| Fist, hold 0.6s | Mute |
| Pinch, then move hand up or down | Volume up / down |

## How it works

1. **Hand tracking:** MediaPipe Hand Landmarker returns 21 landmarks per frame.
2. **Gesture classification:** rule-based logic on landmark geometry. A finger counts as "up" when its tip is farther from the wrist than its middle joint, so it works at any hand rotation. Pinch distance is normalized by hand size, so it works at any distance from the camera.
3. **Swipe detection:** a sliding time window of palm positions. A swipe is large horizontal movement with little vertical movement.
4. **Hold and cooldown state machine:** a gesture must be held before it fires, then locks until released. This stops one gesture from firing dozens of times per second.
5. **Smoothing:** an exponential moving average on palm position reduces jitter.
6. **Actions:** key presses are sent with PyAutoGUI, mapped through `config.json`.

The gesture logic (`gestures.py`, `swipe.py`, `controller.py`) has no camera dependency, so it is unit tested and runs in CI.

## Install

Requires Python 3.9+ and a webcam.

```bash
git clone https://github.com/YOUR-USERNAME/gesture-control.git
cd gesture-control
python -m venv venv
venv\Scripts\activate        # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
```

The hand model file `hand_landmarker.task` is included in the repo. If it is missing, download it from the
[MediaPipe model page](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker) and place it in the project root.

## Run

```bash
python main.py
```

Click the window you want to control (slides, video) so it has focus. Press **Esc** in the camera window to quit.

## Configuration

Edit `config.json` to change timings, thresholds, and key mappings:

```json
{
  "hold_time": 0.6,
  "cooldown": 1.0,
  "pinch_threshold": 0.25,
  "volume_step": 0.04,
  "keymap": { "SWIPE_RIGHT": "right", "SWIPE_LEFT": "left" }
}
```

## Tests

```bash
python -m pytest -v
```

## Project structure

```
main.py          camera loop and on-screen display
hand_tracker.py  MediaPipe wrapper
gestures.py      gesture classification
swipe.py         swipe detection
controller.py    hold/cooldown state machine
actions.py       key press output
tests/           unit tests
```

## Limitations and future ideas

- Works best with good lighting and one hand in frame.
- Virtual mouse mode (index finger moves the cursor, pinch to click).
- Train a custom gesture classifier on recorded landmark data.
- Settings UI for remapping gestures.