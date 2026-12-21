"""Exercise the title menu without touching the player's scores."""
import unittest
from unittest.mock import patch

import GemDrift


@patch("GemDrift.ArcadeSound.play", new=lambda self, name: None)
@patch("builtins.print")
class MenuTests(unittest.TestCase):
    def test_facet_animation(self, output):
        poses = [GemDrift.facet_pose(t) for t in (0, .7, 1.4, 2, 2.7)]
        self.assertEqual([pose[0] for pose in poses], [0, 1, 2, 1, 0])
        self.assertTrue(GemDrift.facet_pose(3.2)[1])
        self.assertFalse(GemDrift.facet_pose(3.5)[1])
        frames = [list(GemDrift.facet_rows(*pose)) for pose in poses]
        self.assertEqual(frames[0], frames[-1])
        self.assertTrue(all(len(frame) == 7 for frame in frames))
        self.assertNotEqual(frames[0], list(GemDrift.facet_rows(0, True)))

    def test_combo_lights_visor_and_blades(self, output):
        normal = "".join(GemDrift.facet_rows())
        cheer = "".join(GemDrift.facet_rows(cheer=True))
        self.assertIn("38;5;196", normal)
        self.assertNotIn("38;5;45;", normal)
        self.assertIn("38;5;45;", cheer)

    def test_scores_and_quit_without_starting(self, output):
        with patch.object(GemDrift, "key", side_effect="s\r\x1bsss\r"), \
                patch.object(GemDrift, "high_scores", return_value=[]) as scores, \
                patch.object(GemDrift, "fresh") as fresh:
            GemDrift.play()
            scores.assert_called_once_with()
            fresh.assert_not_called()
            self.assertIn("TOP 10", output.call_args_list[2].args[0])

    def test_files_during_round(self, output):
        with patch.object(GemDrift, "key", side_effect="\rdmssss\r"+"d"*30+"\x1bwwww\rq"):
            GemDrift.play()
        frames = [call.args[0] for call in output.call_args_list]
        self.assertTrue(any("Project QUACK" in frame for frame in frames))
        self.assertTrue(any("twenty-seven" in frame for frame in frames))
        self.assertEqual(frames[2], frames[-1])

    def test_hint_dialogue_cycles_without_spending_moves(self, output):
        lines = GemDrift.HINT_LINES
        self.assertEqual(len(lines), len(set(lines)))
        with patch.object(GemDrift, "key", side_effect="\r"+"h"*(len(lines)+1)+"\x1bq"):
            GemDrift.play()
        frames = [call.args[0] for call in output.call_args_list]
        for frame, line in zip(frames[2:-1], lines + lines[:1]):
            self.assertIn("Facet: " + line, frame)
            self.assertIn("Swap the [ ] and ( ) gems.", frame)
            self.assertIn("Moves 30", frame)
        self.assertNotIn("Facet: ", frames[-1])

    def test_resume_preserves_board(self, output):
        with patch.object(GemDrift, "key", side_effect="\rdm q"):
            GemDrift.play()
        screens = [call.args[0] for call in output.call_args_list]
        self.assertIn("RESUME", screens[3])
        self.assertEqual(screens[2], screens[4])


if __name__ == "__main__":
    unittest.main()
