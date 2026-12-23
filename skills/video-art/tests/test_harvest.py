from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from airflow import Wind
from videoart import Grain,smoke,Walk
import numpy as np
g=Wind(peak=1,width=.6,crossing=.5,center=.5)
rev=Wind(peak=1,width=.6,crossing=.5,center=.5,direction=-1)
for w,h in [(480,270),(270,480)]:
    bg=np.zeros((h,w,3),np.uint8)
    roots=np.column_stack([np.linspace(10,w-10,90),np.full(90,h-1)])
    crop=Grain(roots,55,w,[g],3)
    stems,ears=crop.geometry(1.4)
    assert np.allclose(stems[:,0],roots) and np.allclose(stems[:,-1],ears[:,0])
    assert np.std(crop.lag)>.05 and np.array_equal(crop.draw(bg,1.4),crop.draw(bg,1.4))
    assert crop.angles[90].mean()>Grain(roots,55,w,[rev],3).angles[90].mean()
    def center(gust):
        a=smoke(bg,2,(w/2,h/2),[gust],drift=0)
        return np.average(np.arange(w),weights=a.sum(axis=(0,2)))
    assert center(g)>w/2>center(rev)
    assert not smoke(bg,2,(0,1),[g],visible=np.zeros((h,w))).any()
route=Walk([(20,260,100),(20,150,80),(130,90,60),(155,40,50)])
b=route.beats[1]
assert route.pose(b)['shoulder']>route.pose(b)['load']
for n in range(0,int(route.beats[-1])-1):
    side='left' if n%2==0 else 'right'
    a,c=[route.pose(n+v)[side] for v in (.01,1.09)]
    assert a['planted'] and c['planted'] and np.array_equal(a['foot'],c['foot'])
assert np.array_equal(route.pose(100)['center'],route.pose(101)['center'])
print('Harvest OK')
