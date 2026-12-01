"""Webcam lifecycle, processing thread and MJPEG frame source."""
import os
import threading
import time
from collections import deque
import cv2
import config
from backend import database
from backend.finger_counter import Stabilizer, gesture_name, summarize
from backend.hand_detector import HandDetector

OPEN_ERROR = ("Could not open camera {i}. Make sure it is connected, not used by another app, "
              "and that Windows Settings > Privacy > Camera allows desktop apps.")


def _backend():
    return cv2.CAP_DSHOW if os.name == "nt" else cv2.CAP_ANY


def list_cameras():
    found = []
    for i in range(config.MAX_CAMERA_PROBE):
        cap = cv2.VideoCapture(i, _backend())
        if cap.isOpened():
            found.append({"index": i, "name": f"Camera {i}"})
        cap.release()
    return found


class CameraManager:
    def __init__(self, stats, db_path=None):
        self.stats, self.db_path = stats, db_path
        self._start_lock, self._state_lock = threading.Lock(), threading.Lock()
        self._cond = threading.Condition()
        self._stop = threading.Event()
        self._thread = None
        self._jpeg, self._frame_id, self._seq = None, 0, 0
        self._state = {}
        self._set(camera="stopped", error=None, hands=0, left=0, right=0, total=0,
                  gesture="No Hand Detected", confidence=None, fps=0.0)

    # ---- state -------------------------------------------------------
    def _set(self, **kw):
        with self._state_lock:
            self._state.update(kw)
            self._state["event_seq"] = self._seq
            self._state["status_text"] = ("Hand detected" if self._state.get("hands")
                                          else "No Hand Detected")

    def state(self):
        with self._state_lock:
            return dict(self._state)

    @property
    def running(self):
        return self._thread is not None and self._thread.is_alive()

    # ---- control -----------------------------------------------------
    def start(self, index=0):
        with self._start_lock:
            if self.running:
                return True, "Camera already running."
            cap = cv2.VideoCapture(index, _backend())
            ok = cap.isOpened() and cap.read()[0]
            if not ok:
                cap.release()
                msg = OPEN_ERROR.format(i=index)
                self._set(camera="error", error=msg)
                return False, msg
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
            self._stop.clear()
            self._set(camera="running", error=None)
            self._thread = threading.Thread(target=self._loop, args=(cap,), daemon=True)
            self._thread.start()
            return True, "Camera started."

    def stop(self):
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=5)
        with self._cond:
            self._cond.notify_all()
        if self.state()["camera"] != "error":
            self._set(camera="stopped")
        return True, "Camera stopped."

    # ---- streaming ---------------------------------------------------
    def frames(self):
        last = -1
        while self.running:
            with self._cond:
                self._cond.wait(timeout=1)
                jpeg, fid = self._jpeg, self._frame_id
            if jpeg is not None and fid != last:
                last = fid
                yield b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + jpeg + b"\r\n"

    # ---- worker ------------------------------------------------------
    def _record(self, change):
        left, right, n = change
        total = left + right
        try:
            database.add_detection(left, right, total, n, gesture_name(total), self.db_path)
        except Exception as exc:  # DB problems must never kill the camera
            print("DB error:", exc)
        self.stats.record(left, right, total, n)
        self._seq += 1

    def _loop(self, cap):
        detector = None
        try:
            detector = HandDetector()
            stab, stamps, fails = Stabilizer(), deque(maxlen=30), 0
            while not self._stop.is_set():
                ok, frame = cap.read()
                if not ok:
                    fails += 1
                    if fails >= 30:
                        raise RuntimeError("Camera disconnected or stopped responding.")
                    time.sleep(0.03)
                    continue
                fails = 0
                frame = cv2.flip(frame, 1)               # mirror view
                hands = detector.detect(frame)
                detector.draw(frame, hands)
                raw, conf = (summarize(hands) if hands else (None, None))
                change = stab.update(raw)
                if change is not None and change[2] > 0:
                    self._record(change)
                stamps.append(time.time())
                span = stamps[-1] - stamps[0]
                fps = (len(stamps) - 1) / span if span > 0 else 0.0
                left, right, n = stab.stable
                ok, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, config.JPEG_QUALITY])
                if ok:
                    with self._cond:
                        self._jpeg, self._frame_id = buf.tobytes(), self._frame_id + 1
                        self._cond.notify_all()
                self._set(hands=n, left=left, right=right, total=left + right,
                          gesture=gesture_name(left + right) if n else "No Hand Detected",
                          confidence=round(conf, 3) if conf else None, fps=round(fps, 1))
        except Exception as exc:
            self._set(camera="error", error=str(exc))
        finally:
            cap.release()                                 # always free the webcam
            if detector:
                detector.close()
            self._jpeg = None
            self._set(hands=0, left=0, right=0, total=0, gesture="No Hand Detected",
                      confidence=None, fps=0.0)
            if self.state()["camera"] == "running":
                self._set(camera="stopped")
