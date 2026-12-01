# AI Real-Time Finger Detection & Counting System

Local web app that counts raised fingers (0-10) from your webcam using Python, Flask, OpenCV and MediaPipe, with voice announcements, live statistics, charts and SQLite history.

## Objectives
Detect hands live, recognise each finger, count 0-10 (two hands), show results in real time, announce by voice, track left/right hands, show stats/graphs, keep history.

## Features
- Live MJPEG webcam stream with hand landmarks, start/stop, camera selection, error messages
- Per-hand finger counting, left/right/combined total, up to 10
- Stabilization (frame voting, debounce, hand-loss grace period)
- English voice (Web Speech API): ON/OFF, repeat, volume, voice choice; speaks only on stable change
- Dashboard stats, 4 Chart.js graphs, SQLite history (survives restarts)
- Dark responsive UI (Bootstrap 5)

## Tech stack
Python 3.11, Flask 3.0.3, opencv-contrib-python 4.10.0.84, mediapipe 0.10.14, numpy 1.26.4, SQLite, Bootstrap 5, Chart.js, Bootstrap Icons, Web Speech API.
(mediapipe 0.10.14 is pinned because newer releases removed the `mp.solutions.hands` API. Use Python 3.10-3.12, 64-bit.)

## Installation (Windows CMD)
```
cd AI-Finger-Detection
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Open **http://127.0.0.1:5000** in Chrome or Edge, press **Start Camera**, allow camera access.
Run tests: `python -m unittest discover tests`  (internet is needed once for CDN files: Bootstrap, Chart.js, icons)

## Folder structure
```
app.py  config.py  requirements.txt
backend/   camera.py hand_detector.py finger_counter.py statistics.py database.py routes.py
templates/index.html
static/css/style.css   static/js/{camera,detection,voice,charts,dashboard}.js
database/detection.db (auto-created)   tests/
```

## API
| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | Dashboard |
| GET | /video_feed | MJPEG stream |
| GET | /api/cameras | List cameras |
| POST | /api/camera/start | `{"index":0}` start camera |
| POST | /api/camera/stop | Stop camera, release webcam |
| GET | /api/detection | Current stable result |
| GET | /api/statistics | Stats + chart data |
| GET | /api/history?limit=50 | Recent detections |
| POST | /api/history/clear | Delete history |
| POST | /api/statistics/reset | Reset session stats |
| GET/POST | /api/voice/settings | Voice preferences |

## Detection algorithm
1. Frame is mirrored, MediaPipe returns 21 landmarks + Left/Right label per hand (duplicate labels fixed by screen position).
2. Index/middle/ring/little: up when tip is farther from the wrist than the PIP joint (works for any rotation).
3. Thumb: joint angle (landmarks 2-3-4) > 150 degrees AND tip far from index base (landmark 5).
4. Left + right counts are summed (max 10), one count per hand.
5. Stabilizer: majority vote over 8 frames (75%), 0.3 s debounce, 12-frame grace when a hand is lost. Only stable changes are saved/announced. Tune values in `config.py`.

## Troubleshooting
- **Camera error**: close Zoom/Teams/other apps; Windows Settings > Privacy > Camera > allow desktop apps.
- **Wrong camera**: choose another in Settings, press Refresh cameras.
- **pip fails for mediapipe**: use 64-bit Python 3.10-3.12 (not 3.13).
- **No voice**: use Chrome/Edge, check voice is ON and volume is up.
- **Count unstable**: improve lighting, keep hand 40-80 cm away, adjust `config.py`.
- **Port busy**: change `PORT` in `config.py`.

## Future improvements
Custom gestures, sign language, gesture mouse/slides/media control, multi-camera.
