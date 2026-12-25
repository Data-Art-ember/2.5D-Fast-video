"""Sample a paired GNM gait by ground travel. A stride includes two steps."""
import json
from pathlib import Path
import numpy as np
from .mocap import reference


def visitor_cycle(folder=None):
    folder = Path(folder or Path(__file__).resolve().parents[2] / "assets/motion")
    track = json.loads((folder / "visitor.json").read_text())
    a = np.asarray(track["cycle"], float)
    if a.shape != (64, 6) or not np.isfinite(a).all():
        raise ValueError("Expected 64 samples of six paired joint differences")
    a -= np.roll(a, 32, axis=0)
    freq = np.fft.rfftfreq(len(a))
    filt = np.exp(-.5 * (6 * np.pi * freq)**2)
    a = np.fft.irfft(np.fft.rfft(a, axis=0)*filt[:,None], axis=0)
    a /= np.maximum(.001, abs(a).max(axis=0))
    for j in range(1, 5):
        if (a[:,0] @ a[:,j] > 0) != (j == 1):
            a[:,j] *= -1
    a = np.roll(a, -a[:,0].argmax(), axis=0)
    torso = reference("walk", folder)

    def sample(distance, stride, height, offset=0):
        if min(stride, height) <= 0 or not np.isfinite([distance,stride,height,offset]).all():
            raise ValueError("Use positive stride and height and finite inputs")
        phase = (distance / stride + offset) % 1
        i = int(phase * 64) % 64
        f = phase * 64 - i
        pose = (1-f)*a[i] + f*a[(i+1)%64]
        return {**dict(zip(track["channels"], pose)), "phase":phase,
                "torso_px":torso(phase*2, height)}
    return sample
