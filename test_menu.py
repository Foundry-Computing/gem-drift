"""Exercise the title menu without touching the player's scores."""
import unittest
from unittest.mock import patch

import GemDrift


@patch("GemDrift.ArcadeSound.play", new=lambda self, name: None)
@patch("builtins.print")
class MenuTests(unittest.TestCase):
    def test_scores_and_quit_without_starting(self, output):
        with patch.object(GemDrift, "key", side_effect="s\r\x1bss\r"), \
                patch.object(GemDrift, "high_scores", return_value=[]) as scores, \
                patch.object(GemDrift, "fresh") as fresh:
            GemDrift.play()
            scores.assert_called_once_with()
            fresh.assert_not_called()
            self.assertIn("TOP 10", output.call_args_list[2].args[0])

    def test_resume_preserves_board(self, output):
        with patch.object(GemDrift, "key", side_effect="\rdm q"):
            GemDrift.play()
        screens = [call.args[0] for call in output.call_args_list]
        self.assertIn("RESUME", screens[3])
        self.assertEqual(screens[2], screens[4])


if __name__ == "__main__":
    unittest.main()
