"""In-memory session statistics built from real stable detection events."""
import threading
import time
from collections import deque
from backend.finger_counter import gesture_name

BUCKET_SEC, BUCKETS = 15, 20


class Statistics:
    def __init__(self):
        self._lock = threading.Lock()
        self.reset()

    def reset(self):
        with self._lock:
            self.start = time.time()
            self.dist = [0] * 11
            self.events = deque(maxlen=5000)   # event timestamps
            self.one_hand = self.two_hands = 0

    def record(self, left, right, total, hands):
        with self._lock:
            self.dist[total] += 1
            self.events.append(time.time())
            if hands == 1:
                self.one_hand += 1
            elif hands == 2:
                self.two_hands += 1

    def snapshot(self):
        with self._lock:
            now = time.time()
            total = sum(self.dist)
            most = None
            if total:
                n = max(range(11), key=lambda i: (self.dist[i], -i))
                most = {"count": n, "name": gesture_name(n), "times": self.dist[n]}
            labels, values = [], []
            for i in range(BUCKETS):
                end = now - (BUCKETS - 1 - i) * BUCKET_SEC
                labels.append(time.strftime("%H:%M:%S", time.localtime(end)))
                values.append(sum(1 for t in self.events if end - BUCKET_SEC < t <= end))
            top = sorted(((i, c) for i, c in enumerate(self.dist) if c), key=lambda x: -x[1])[:5]
            return {
                "total_detections": total, "distribution": list(self.dist),
                "most_common": most, "duration": int(now - self.start),
                "activity": {"labels": labels, "values": values},
                "top": [{"label": str(i), "times": c} for i, c in top],
                "hands_split": {"one": self.one_hand, "two": self.two_hands},
            }
