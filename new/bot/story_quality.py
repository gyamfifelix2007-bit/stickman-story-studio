"""Simple pre-render checks for story structure and visual variety."""
import re
def inspect(board):
    scenes = board.get("scenes", [])
    notes = []
    if not scenes:
        return ["No scenes were generated."]
    first = scenes[0].get("narration", "").strip()
    if len(first.split()) > 18:
        notes.append("Opening line is long. Consider a sharper first-five-second hook.")
    if re.match(r"(?i)^(hello|hi|welcome|today we)", first):
        notes.append("Avoid a greeting at the opening; begin with a question, danger, or surprise.")
    backgrounds = [s.get("background") for s in scenes]
    if len(set(backgrounds)) < min(3, len(scenes)):
        notes.append("Background variety is low. Add more location changes.")
    if len(scenes) < 8:
        notes.append("Storyboard has fewer than 8 visual beats; consider adding more story moments.")
    for i, scene in enumerate(scenes, 1):
        line = scene.get("narration", "")
        if len(line.split()) > 14:
            notes.append(f"Scene {i}: narration is long for a single visual beat.")
        if not scene.get("characters"):
            notes.append(f"Scene {i}: no character is staged.")
    return notes or ["No basic structural issues detected. Human review is still required."]
