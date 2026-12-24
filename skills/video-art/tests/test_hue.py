import json, sys, tempfile, unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from videoart import (
    profile,
    body_track,
    beat,
    check_stride,
    sleeve_map,
    canopy,
    rain_contact,
)
from preflight import references, check


class Hue(unittest.TestCase):
    def test_tracks(self):
        for role in ("adult", "child", "lamp"):
            f, t = profile(role)
            self.assertEqual(f(0).shape, (14,))
            self.assertGreater(np.linalg.norm(f(0) - f(0.51)), 0.01)
            if role == "lamp":
                np.testing.assert_allclose(f(t), f(t + 4))
                np.testing.assert_allclose(f(1)[10:], 0)
            else:
                np.testing.assert_allclose(f(0.3), f(2.3), atol=1e-6)
        with self.assertRaises(ValueError):
            body_track(np.zeros((12, 33, 4)))

    def test_sleeve(self):
        M = sleeve_map([2, 4], [5, 4], [1, 1], [1, 7])
        np.testing.assert_allclose(M @ [5, 4, 1], [1, 7])
        np.testing.assert_allclose(M @ [2, 4, 1], [1, 1])
        self.assertAlmostEqual(np.linalg.norm(M[:, 1]), 1)

    def test_weather(self):
        for size in (16, 67):
            a = np.ones((size, size))
            a[:, 0] = 0
            f = canopy(a, [(1, 0, 6, 6, 3, 1), (size - 1, size - 1, 5, 6, 4, 0.8)])
            x, y = f(0.4)
            self.assertFalse(x[:, 0].any())
            self.assertTrue(x.any())
            self.assertFalse(f(0.4, strength=0)[1].any())
            f(4)
            np.testing.assert_array_equal(y, f(0.4)[1])
            for k in ("petal", "drip"):
                event = rain_contact(1, (2, 5), size, kind=k)
                self.assertIsNone(event(0.9))
                self.assertEqual(event(1)["phase"], "strike")
                self.assertEqual(event(4)["y"], size)
                self.assertEqual(event(6)["x"], event(5)["x"])
                self.assertAlmostEqual(event(6)["hit_age"] - event(5)["hit_age"], 1)
                self.assertTrue(
                    np.all(np.diff([event(t)["y"] for t in np.arange(1, 3, 0.01)]) >= 0)
                )

    def test_cadence(self):
        for fps in (24, 60):
            t = np.arange(fps * 8) / fps
            self.assertEqual(len(check_stride(beat(t, 1.1), fps)), 0)
            old = 7 * (1.105 * t / 8.4 - 0.052 * (1 + np.tanh((t - 3.85) / 0.55)))
            self.assertGreater(len(check_stride(old, fps)), 0)

    def test_plan(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "Prompt.md").write_text("test")
            a = dict(
                id="A",
                action="walk",
                contacts="shoe",
                walking=True,
                sources=["adult"],
                intervals=["a.npy"],
            )
            plan = dict(styles=dict(night={}), fps=24, actors=[a])

            def run():
                (p / "MotionPlan.json").write_text(json.dumps(plan))
                return check(p)

            with self.assertRaises(ValueError):
                run()
            plan["styles"]["night"] = {
                x.name: "test " + x.name for x in references("night")
            }
            np.save(p / "a.npy", beat(np.arange(96) / 24, 1.1))
            self.assertTrue(run())
            a["sources"] = []
            with self.assertRaises(ValueError):
                run()
            a["sources"] = ["adult"]
            np.save(p / "a.npy", np.zeros(96))
            with self.assertRaises(ValueError):
                run()


if __name__ == "__main__":
    unittest.main()
