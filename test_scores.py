"""Run with python -B test_scores.py to check persistence in a disposable home."""
import os
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import GemDrift


class ScoreTests(unittest.TestCase):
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
