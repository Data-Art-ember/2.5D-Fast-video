import sys, unittest, importlib.util
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))


@unittest.skipUnless(importlib.util.find_spec("moderngl"), "GPU optional")
class TestGPU(unittest.TestCase):
    def test_passes(self):
        import moderngl as gl
        from videoart.gpu import Light
        from videoart.gpu_mesh import Mesh
        from videoart.gpu_strokes import Grass

        try:
            c = gl.create_standalone_context()
        except Exception as error:
            self.skipTest(str(error))
        a = np.random.default_rng(8).integers(0, 256, (48, 65, 3), dtype="uint8")
        z = np.zeros((12, 13), "f")
        mesh = Mesh(c, (65, 48), (65, 48), (13, 12))
        np.testing.assert_array_equal(mesh.draw(a, z, z), a)
        np.testing.assert_array_equal(mesh.draw(a, z + 1, z)[:, :-1], a[:, 1:])
        lamp = Light(a, z.shape, c)
        params = np.zeros((*z.shape, 3), "f")
        np.testing.assert_allclose(lamp.apply(params), a, atol=1)
        params[:, :, 0] = 1
        self.assertFalse(lamp.apply(params).any())
        grass = Grass((65, 48), c)
        im = np.zeros_like(a)
        b = grass.draw(
            im,
            [(np.float32([[[1, 1], [25, 30]], [[10, 1], [32, 30]]]), (255, 255, 0), 1)],
        )
        self.assertTrue(b[1, 1, 0] and b[1, 10, 0])
        self.assertFalse(b[42:].any())
