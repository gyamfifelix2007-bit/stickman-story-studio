"""Maps story beats to optional sound-effect files in assets/sfx/."""
from pathlib import Path
import re

MAP = {
 "run": "footsteps.wav", "chase": "footsteps.wav", "fight": "impact.wav",
 "danger": "whoosh.wav", "discovery": "reveal.wav", "door": "door.wav",
 "fall": "impact.wav", "jump": "whoosh.wav"
}
def cues_for(board, scene_ends, asset_dir):
    start, cues = 0.0, []
    for scene, end in zip(board.get("scenes", []), scene_ends):
        words = (scene.get("narration","") + " " + str(scene.get("characters",[]))).lower()
        motion = " ".join(str(c.get("motion","")) for c in scene.get("characters",[]) if isinstance(c,dict))
        key = next((k for k in MAP if re.search(rf"\b{k}\w*\b", words+" "+motion)), None)
        if key:
            file = Path(asset_dir) / MAP[key]
            if file.exists():
                cues.append({"time": start + min(.35, max(0,(end-start)*.2)), "file": str(file)})
        start = end
    return cues
