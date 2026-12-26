"""Frame transition helpers."""
from PIL import Image
def crossfade(previous, current, progress):
    if previous is None:
        return current
    return Image.blend(previous, current, max(0.0, min(1.0, progress)))
