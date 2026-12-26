"""Image-space animation. RGB uint8, masks in [0,1], times in seconds."""
from .camera import projection, sample
from .light import illuminate, exposure
from .portal import reveal
from .flock import swallows
from .grain import Grain
from .smoke import smoke
from .gait import Walk
from .water import Water
from .leaves import FallingLeaf
from .boat import Rowboat
def __getattr__(name):                                               # Branches alone needs scipy and scikit-image
    if name=='Branches': from .branches import Branches; return Branches
    raise AttributeError(name)

from pathlib import Path as _Path
WEBGL_ENTRY = _Path(__file__).with_name("webgl") / "index.mjs"
from .mocap import reference
from .weather import impacts
from .sequence import through_mist
from .acting import reach3d, sleeve_seam
from .body_motion import body_track, channels, profile, cycle, gesture
from .stride import beat, check_stride, sleeve_map
from .wet_foliage import canopy, rain_contact

from .back_panel import back_panel, hem_offsets
from .footage import MotionPlate, footage, blend_plate
from .matte import clean_plate, steady_matte
from .effects import gain
from .windfield import Wind, WindField, cloud_drift
from .reeds import Reeds
from .steam import rim_alpha, steam
from .synth6k import bake_b5
from .matsynth import surface_light
