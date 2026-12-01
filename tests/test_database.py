import os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend import database as db
from backend.statistics import Statistics


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "t.db"); db.init_db(self.path)

    def test_save_and_read(self):
        db.add_detection(2, 3, 5, 2, "Five Fingers", self.path)
        h = db.get_history(path=self.path)
        self.assertEqual(len(h), 1); self.assertEqual((h[0]["left"], h[0]["right"], h[0]["total"]), (2, 3, 5))

    def test_clear(self):
        db.add_detection(0, 1, 1, 1, "One Finger", self.path); db.clear_history(self.path)
        self.assertEqual(db.get_history(path=self.path), [])

    def test_persist_and_settings(self):
        db.add_detection(0, 1, 1, 1, "One Finger", self.path)
        db.init_db(self.path)                              # "restart"
        self.assertEqual(len(db.get_history(path=self.path)), 1)
        db.set_setting("voice", {"enabled": False}, self.path)
        self.assertEqual(db.get_setting("voice", path=self.path), {"enabled": False})

    def test_statistics(self):
        s = Statistics(); s.record(0, 2, 2, 1); s.record(0, 2, 2, 1); s.record(5, 5, 10, 2)
        snap = s.snapshot()
        self.assertEqual(snap["total_detections"], 3); self.assertEqual(snap["most_common"]["count"], 2)
        self.assertEqual(snap["distribution"][10], 1); self.assertEqual(snap["hands_split"], {"one": 2, "two": 1})
        s.reset(); self.assertEqual(s.snapshot()["total_detections"], 0)


if __name__ == "__main__":
    unittest.main()
