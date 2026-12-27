"""Exercise the actual decoder with two short lossless clips."""
import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from qc import inspect


class TestFlashReview(unittest.TestCase):
    def test_partial_flash_fade_and_cut(self):
        for fps, base, peak in [(24, 0, 255), (48, 255, 0)]:
            with self.subTest(fps=fps), tempfile.TemporaryDirectory() as folder:
                movie = Path(folder) / "test.mp4"
                frames = np.full((11, 126, 224), base, np.uint8)
                frames[2, :, :112] = peak
                frames[5] = 128
                frames[6:] = peak
                frames[8] = base
                subprocess.run([
                    "ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "gray",
                    "-s", "224x126", "-r", str(fps), "-i", "pipe:0", "-c:v",
                    "libx264", "-crf", "0", "-pix_fmt", "yuv420p", str(movie)
                ], input=frames.tobytes(), check=True)
                for cuts, expected in [((), [8, 2]), ((8, 9), [2])]:
                    with contextlib.redirect_stdout(io.StringIO()) as output:
                        self.assertFalse(inspect(movie, 11, fps, False, cuts))
                    hits = json.loads(output.getvalue())["flash_candidates"]
                    self.assertEqual([hit["frame"] for hit in hits], expected)
                    self.assertEqual(hits[-1]["fraction"], 0.5)
                    self.assertAlmostEqual(hits[-1]["seconds"], 2 / fps, places=5)


if __name__ == "__main__":
    unittest.main()
