"""Planar two-bone IK. Give both hands targets on the same rigid tool."""
import numpy as np

def reach(root, target, upper, lower, bend=1):
    a,b=np.asarray(root,float),np.asarray(target,float)
    d=np.linalg.norm(b-a)
    tol=1e-12*max(upper,lower)
    if min(upper,lower)<=0 or d<abs(upper-lower)-tol or d>upper+lower+tol or d==0:
        raise ValueError("Move shoulder or adjust grip before solving")
    u=(b-a)/d
    if abs(d-upper-lower)<=tol: return a+upper*u
    x=(upper**2-lower**2+d*d)/(2*d)
    return a+x*u+np.sign(bend)*np.array([-u[1],u[0]])*np.sqrt(max(0,upper**2-x*x))

def tool(pivot,angle,distances):
    return np.asarray(pivot)+np.outer(distances,[np.cos(angle),np.sin(angle)])

def _unit(v):
    length = np.linalg.norm(v)
    if not np.isfinite(length) or length < 1e-8:
        raise ValueError("Choose a stable nonparallel guide")
    return v / length


def reach3d(root, grip, upper, lower, pole):
    """Elbow in world units. Pole is a direction toward the bend."""
    a = np.asarray(root, float)
    delta = np.asarray(grip, float) - a
    axis = _unit(delta)
    x, y = reach((0, 0), (np.linalg.norm(delta), 0), upper, lower)
    if abs(y) <= 1e-7 * max(upper,lower):
        return a + x * axis
    side = _unit(np.cross(np.cross(axis, pole), axis))
    return a + x * axis + y * side


def sleeve_seam(elbow, wrist, normal, roll, radii):
    """Five seam points in 3D. Supply a transported normal and continuous radians."""
    start = np.asarray(elbow, float)
    delta = np.asarray(wrist, float) - start
    axis = _unit(delta)
    across = _unit(np.cross(axis, normal))
    outward = np.cross(across, axis)
    # Quarter stations inspired by GNM Body's procedural limb helpers.
    t = np.linspace(0, 1, 5)[:, None]
    radius = np.broadcast_to(radii, (5,))[:, None]
    return start + t * delta + radius * (
        np.cos(t * roll) * outward + np.sin(t * roll) * across)
