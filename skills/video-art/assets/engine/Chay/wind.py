"""One wind and step clock. Positions are measured left to right across the view."""
import json
import numpy as np
from videoart.stride import beat, check_stride
from videoart.windfield import Wind, WindField

fps = 48
air = WindField(tuple(Wind(t, width, .65, .5, -1) for t, width in (
    (1.48, .44), (3.04, .25), (4.82, .61), (6.36, .30), (8.45, .54), (9.81, .27)
)), speed=-.62, boost=.36)

def sample(t):
    row = [float(beat(t, 2.68, variation=.062)), float(air.travel(t, .5))]
    for x in np.linspace(-.2, 1.2, 15):
        row.append(float(air.strength(t, x)))
    return row

if __name__ == '__main__':
    data = [sample(i / fps) for i in range(-48, 529)]
    assert not len(check_stride([row[0] for row in data], fps))
    print(json.dumps(data))
