"""Depth-ordered local passes. Preserve source pixels outside soft coverage."""
from PIL import Image

def compose(base, t, passes):
    """passes: ordered pairs (mask or None, draw(image,t) returning RGB image)."""
    result=base.convert("RGB").copy()
    for mask,draw in passes:
        if mask is not None and (mask.size!=result.size or mask.mode!='L'):
            raise ValueError("Mask must be grayscale and match the canvas")
        layer=draw(result.copy(),t)
        if layer.size!=result.size or layer.mode!='RGB':
            raise ValueError("Pass changed frame dimensions or color mode")
        result=layer if mask is None else Image.composite(layer,result,mask)
    return result
