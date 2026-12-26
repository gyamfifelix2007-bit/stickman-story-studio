"""Lightweight cinematic camera moves for Pillow-rendered scenes."""
from PIL import Image
import math

def apply_camera(image, camera, progress):
    """Crop/resize with gentle zoom and pan. camera values are normalized."""
    if not isinstance(camera, dict):
        return image
    zoom_in = float(camera.get("zoom", 1.0))
    zoom_out = float(camera.get("zoom_end", zoom_in))
    zoom = max(1.0, min(1.35, zoom_in + (zoom_out - zoom_in) * progress))
    pan_x = float(camera.get("pan_x", 0.0))
    pan_y = float(camera.get("pan_y", 0.0))
    pan_end_x = float(camera.get("pan_end_x", pan_x))
    pan_end_y = float(camera.get("pan_end_y", pan_y))
    cx = 0.5 + (pan_x + (pan_end_x-pan_x)*progress)
    cy = 0.5 + (pan_y + (pan_end_y-pan_y)*progress)
    w, h = image.size
    cw, ch = w/zoom, h/zoom
    left = max(0, min(w-cw, cx*w-cw/2))
    top = max(0, min(h-ch, cy*h-ch/2))
    return image.crop((int(left), int(top), int(left+cw), int(top+ch))).resize((w,h), Image.Resampling.LANCZOS)
