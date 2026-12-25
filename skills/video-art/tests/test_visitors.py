import numpy as np
from videoart.visitors import visitor_cycle
from videoart.wet_foliage import leaf_drips


def test_stride():
    walk = visitor_cycle()
    a,b,c = [walk(x,40,80,.13) for x in (0,20,40)]
    assert np.isclose(a['ankle'], -b['ankle'])
    assert np.isclose(c['wrist'], a['wrist'])
    assert np.isfinite(a['torso_px']).all()


def test_impact():
    d = leaf_drips([(20,60,170)],4,5)
    events = [v for t in np.arange(0,4,.01) for v in d(t)]
    assert any(len(v['rings'])==2 for v in events)
    assert all(v['y']==170 if v['rings'] else v['y']<=170 for v in events)
    assert all(not v['rings'] for v in events if v['phase']!='water')
