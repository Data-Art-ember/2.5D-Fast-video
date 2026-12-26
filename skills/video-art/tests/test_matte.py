import numpy as np
import pytest
from videoart.matte import steady_matte, clean_plate
from videoart.casting import isolate, unpack


@pytest.mark.parametrize('h,w', [(42, 83), (121, 58)])
def test_edge_and_occlusion(h, w):
    m = np.zeros((h, w), 'u1')
    m[:, :20] = 255
    m[:, 20] = 96
    rgb = np.zeros((h, w, 3), 'u1')
    rgb[:, :20, 0] = 255
    rgb[:, 20:, 2] = 255
    hidden = np.zeros_like(m)
    hidden[:6] = 255
    plain = isolate(rgb, m)
    assert np.array_equal(clean_plate(rgb, m, strength=0), plain)
    p = unpack(clean_plate(rgb, m, occluder=hidden))
    assert not p[:6].any() and not p[:, 21:].any()
    assert (p[6:, 20, 2] < 96).all() and (p[6:, 20, 0] > 0).all()
    assert np.array_equal(p[6:, :, 3], m[6:])
    assert np.array_equal(p[6:, 0, :3], rgb[6:, 0])
    with pytest.raises(ValueError):
        clean_plate(rgb, m, occluder=hidden[:-1])


@pytest.mark.parametrize('h,w', [(48, 96), (105, 112)])
def test_vote_at_boundaries_and_seek(h, w):
    rgb = np.full((h, w, 3), 111, 'u1')
    m = np.zeros((h,w), 'u1')
    m[4:-2, :27] = 255
    glitch = m.copy()
    glitch[13, 15] = 0
    others = [(rgb, m), (rgb, m)]
    x = steady_matte(rgb, glitch, others, strength=1.)
    assert np.array_equal(x, m)
    assert np.array_equal(steady_matte(rgb, glitch), glitch)
    assert np.array_equal(steady_matte(rgb, glitch, others, strength=0), glitch)
    assert np.array_equal(steady_matte(rgb, glitch, others[::-1], strength=1), x)
    with pytest.raises(ValueError):
        steady_matte(rgb, glitch, others[:1])
    with pytest.raises(ValueError):
        steady_matte(rgb, glitch, others, strength=float('nan'))
