"""Exercise the actual CLI, encoder and spawned workers."""
import json
from pathlib import Path
import subprocess
import sys
import pytest

ROOT = Path(__file__).resolve().parents[1]
S = ROOT / 'scripts'
SCENE = """from PIL import Image
def frame(t):
    return Image.new('RGB',(32,32),'white')
"""


def render(folder, out, *opts):
    return subprocess.run([sys.executable, S/'render.py', folder, out,
                           '--fps','4','--seconds','1','--legacy',*opts],capture_output=True,text=True)


def plan(folder):
    (folder/'Prompt.md').write_text('Empty courtyard')
    shot = dict(end=1,refs=['A'],action='rain',ambience='rain',music='N/A',events=[])
    data = dict(workflow=2,fps=4,styles={'custom':{'intent':'test'}},actors=[],
                empty_cast_reason='landscape',timeline=dict(duration=1,
                bank={'A':dict(source='plate',lock='gate')},shots=[shot]))
    (folder/'MotionPlan.json').write_text(json.dumps(data))
    (folder/'scene.py').write_text(SCENE)


@pytest.mark.parametrize('name',['demo','lake'])
def test_examples(tmp_path,name):
    out=tmp_path/'example.mp4'
    r=render(ROOT/'assets'/name,out)
    assert r.returncode==0,r.stderr
    subprocess.run([sys.executable,S/'check.py',out,'--fps','4','--seconds','1',
                    '--silent','--size','640x360' if name=='demo' else '1280x720'],check=True)


@pytest.mark.parametrize('arg,value',[('--seconds','0.5'),('--fps','8')])
def test_clock(tmp_path,arg,value):
    plan(tmp_path)
    out=tmp_path/'wrong.mp4'
    r=render(tmp_path,out,arg,value)
    assert r.returncode and 'Match' in r.stderr and not out.exists()


@pytest.mark.parametrize('workers',['1','2'])
def test_local_import(tmp_path,workers):
    plan(tmp_path)
    (tmp_path/'videoart.py').write_text('LOCAL=True')
    (tmp_path/'scene.py').write_text('import videoart\n'+SCENE.replace("'white'","'white' if getattr(videoart,'LOCAL',False) else 'black'"))
    out=tmp_path/'local.mp4'
    r=render(tmp_path,out,'--workers',workers)
    assert r.returncode==0,r.stderr
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',out,'-pix_fmt','gray','-f','rawvideo','-'])
    assert len(raw)==4096 and min(raw)>245


def test_legacy(tmp_path):
    (tmp_path/'Prompt.md').write_text('legacy')
    (tmp_path/'scene.py').write_text(SCENE)
    r=render(tmp_path,tmp_path/'old.mp4')
    assert r.returncode==0 and 'legacy' in r.stderr.lower()


def test_failed_frame(tmp_path):
    plan(tmp_path)
    (tmp_path/'scene.py').write_text(SCENE.replace('    return','    if t>=.5: raise RuntimeError("fail halfway")\n    return'))
    out=tmp_path/'broken.mp4'
    r=render(tmp_path,out)
    assert r.returncode and 'fail halfway' in r.stderr and not out.exists()


def test_existing_capture(tmp_path):
    out=tmp_path/'motion.npz'
    out.write_bytes(b'keep')
    r=subprocess.run([sys.executable,S/'capture_body.py','missing','missing',out,'--end','4'],capture_output=True,text=True)
    assert r.returncode and 'already exists' in r.stderr and out.read_bytes()==b'keep'


def test_bad_plan_never_falls_back(tmp_path):
    plan(tmp_path)
    (tmp_path/'MotionPlan.json').write_text('{}')
    out=tmp_path/'invalid.mp4'
    r=render(tmp_path,out)
    assert r.returncode and 'Missing styles' in r.stderr and not out.exists()


def test_no_clobber(tmp_path):
    plan(tmp_path)
    (tmp_path/'scene.py').write_text("from pathlib import Path\nPath('concurrent.mp4').write_bytes(b'other job')\n"+SCENE)
    out=tmp_path/'concurrent.mp4'
    assert render(tmp_path,out).returncode
    assert out.read_bytes()==b'other job'
