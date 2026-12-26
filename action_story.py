"""Action-first storytelling storyboard builder.

This uses the existing hand-drawn stickman rig and scene library. It does not
call an AI service or scrape YouTube; supply an original story as input.
"""
import re
from . import story

# Existing scene names only: every selection is backed by bot.scenes.
LOCATIONS = ("park", "bedroom", "living_room", "cave_camp", "school_yard", "office")

def _kind(line):
    s = line.lower()
    if re.search(r"\b(chase|chased|escape|escaped|run|ran|flee|fled|pursu)\w*\b", s):
        return "chase"
    if re.search(r"\b(fight|fought|punch|attack|attacked|battle|clash|hit|struck)\w*\b", s):
        return "fight"
    if re.search(r"\b(danger|threat|trap|ambush|monster|enemy|weapon|warning)\w*\b", s):
        return "danger"
    if re.search(r"\b(cry|cried|grief|lost|death|dead|betray|betrayed|alone)\w*\b", s):
        return "emotion"
    if re.search(r"\b(discover|found|find|secret|mystery|reveal|revealed)\w*\b", s):
        return "discovery"
    if re.search(r"\b(home|house|room|family|mother|father|brother|sister)\w*\b", s):
        return "home"
    return "story"

def _split(text):
    # Keep visual beats short: roughly 2–3 seconds at normal narration pace.
    sentences = story.sentences(text)
    beats = []
    for sentence in sentences:
        words = sentence.split()
        while len(words) > 8:
            beats.append(" ".join(words[:8]))
            words = words[8:]
        if words:
            beats.append(" ".join(words))
    return beats

def write(title, text):
    beats = _split(text)
    if not beats:
        raise ValueError("The story is empty.")
    scenes = []
    previous_bg = None
    for i, line in enumerate(beats):
        kind = _kind(line)
        bg = {
            "chase": ("park", "cave_camp", "bedroom"),
            "fight": ("cave_camp", "park", "living_room"),
            "danger": ("bedroom", "cave_camp", "office"),
            "emotion": ("bedroom", "living_room", "park"),
            "discovery": ("office", "cave_camp", "living_room"),
            "home": ("living_room", "bedroom"),
            "story": LOCATIONS,
        }[kind]
        bg = next((candidate for candidate in bg if candidate != previous_bg), bg[0])
        previous_bg = bg

        emotion = story.emotion_for(line)
        motion = {
            "chase": "run",
            "fight": "jump",
            "danger": "look_around",
            "emotion": "facepalm" if emotion in ("sad", "worried") else "think",
            "discovery": "point_up",
            "home": "wave",
            "story": story.motion_for(line),
        }[kind]
        hero_x = .24 if kind == "chase" else .48
        hero_extra = {"move_to_x": .72} if kind == "chase" else {}
        character = story.person("channel", hero_x, .93, .60, motion,
                                 "right" if kind in ("chase", "fight") else "front",
                                 emotion, **hero_extra)
        cast = [character]
        # Stage a second figure for confrontation, pursuit, or a shared emotional beat.
        if kind in ("chase", "fight", "danger", "emotion"):
            rival_motion = "run" if kind == "chase" else ("arms_crossed" if kind == "fight" else "look_around")
            cast.append(story.person("plain", .78, .93, .48, rival_motion,
                                     "left", "angry" if kind in ("fight", "danger") else "worried"))
        # Gentle alternating camera language; all values are normalized.
        camera = {
            "zoom": 1.02 if kind in ("emotion", "discovery", "danger") else 1.0,
            "zoom_end": 1.12 if kind in ("emotion", "discovery", "danger") else 1.04,
            "pan_x": -0.02 if i % 2 == 0 else 0.02,
            "pan_end_x": 0.02 if i % 2 == 0 else -0.02,
            "pan_y": 0.0,
            "pan_end_y": 0.0
        }
        spec = {"narration": line, "background": bg, "characters": cast, "camera": camera}
        if kind == "danger":
            spec["icon"] = "question"
        scenes.append(spec)

    return {
        "youtube_title": title,
        "youtube_description": "An original stickman action story. " + " ".join(beats[:2]),
        "voice_direction": "cinematic storyteller; clear, expressive, suspenseful; vary pace for tension and emotion",
        "fact_check": ["Check any real-world names, dates, locations, or claims before publishing."],
        "scenes": scenes,
    }
