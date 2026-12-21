"""Run with python -B test_scores.py to check persistence in a disposable home."""
import os
import sqlite3
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import GemDrift


class ScoreTests(unittest.TestCase):
    def test_upgrade_and_cutoff(self):
        with tempfile.TemporaryDirectory() as home, patch.dict(
            os.environ, HOME=home, USERPROFILE=home
        ):
            folder = Path(home) / ".gem-drift"
            folder.mkdir()
            db = sqlite3.connect(str(folder / "scores.db"))
            db.execute("""CREATE TABLE scores (id INTEGER PRIMARY KEY,
                        points INTEGER, played TEXT DEFAULT CURRENT_TIMESTAMP)""")
            db.execute("INSERT INTO scores(points) VALUES (100)")
            db.commit()
            db.close()
            self.assertEqual(GemDrift.high_scores()[0][2], "---")
            for score in range(101, 110):
                GemDrift.high_scores(score, "ACE")
            rows = GemDrift.high_scores()
            self.assertEqual(rows[0][2], "ACE")
            self.assertFalse(GemDrift.qualifies(100, rows))
            self.assertTrue(GemDrift.qualifies(101, rows))

    @patch("builtins.print")
    def test_praise_stays_put_while_typing(self, output):
        for best, combo, expected in [(True, "combo", "record"),
                                      (False, "combo", "combo"),
                                      (False, "", "top ten")]:
            output.reset_mock()
            with patch.object(GemDrift, "BEST_LINES", iter(["record"])), \
                    patch.object(GemDrift, "TOP_LINES", iter(["top ten"])), \
                    patch.object(GemDrift, "key", side_effect="ace\r"):
                self.assertEqual(GemDrift.enter_initials(500, best, combo), "ACE")
            for frame in output.call_args_list:
                self.assertIn("Facet: " + expected, frame.args[0])

    @patch("builtins.print")
    def test_initials(self, output):
        with patch.object(GemDrift, "key", side_effect="q1\rrx\x08t\r"):
            self.assertEqual(GemDrift.enter_initials(500), "QRT")
        with patch.object(GemDrift, "key", return_value="\x1b"):
            self.assertEqual(GemDrift.enter_initials(500), "---")

    def test_top_ten_survive_restart(self):
        with tempfile.TemporaryDirectory() as home, patch.dict(
            os.environ, HOME=home, USERPROFILE=home
        ):
            self.assertEqual(GemDrift.high_scores(), [])
            for points in range(15):
                GemDrift.high_scores(points)
            result = subprocess.check_output(
                [sys.executable, "-B", "-c",
                 "import GemDrift as g; print([row[0] for row in g.high_scores()])"],
                text=True,
            )
            self.assertEqual(result.strip(), str(list(range(14, 4, -1))))


if __name__ == "__main__":
    unittest.main()
