"""Turns your story text into a storyboard. Picks scenes, motions and faces from the words.
No AI service, no API key, no internet."""
import json, re


def parse(text):
    data = json.loads(text)
    if not isinstance(data.get("scenes"), list) or not data["scenes"]:
        raise ValueError("storyboard has no scenes")
    if not all(isinstance(s, dict) and str(s.get("narration", "")).strip() for s in data["scenes"]):
        raise ValueError("every scene needs narration")
    return data


def sentences(text):
    """One scene per sentence; long sentences are split at commas."""
    out = []
    for s in re.split(r"(?<=[.!?])\s+", " ".join(text.split())):
        cur = ""
        for part in re.split(r"(?<=[,;:])\s+", s):
            if cur and len((cur + " " + part).split()) > 13:
                out.append(cur)
                cur = part
            else:
                cur = (cur + " " + part).strip()
        if cur:
            out.append(cur)
    return out


def has(line, *words):
    return re.search(r"\b(" + "|".join(words) + r")", line.lower()) is not None


def person(style, x, ground, size, motion, view="front", emotion="neutral", **extra):
    return dict(style=style, x=x, ground=ground, size=size, motion=motion, view=view, emotion=emotion, **extra)


def prof(motion, emotion, x=0.5, view="front", **extra):
    return person("professor", x, 0.92, 0.6, motion, view, emotion, **extra)


def emotion_for(line):
    for emotion, words in (("sad", ("sad", "lost", "die", "death", "cry", "alone", "fail")),
                           ("angry", ("angry", "anger", "fight", "hate", "rage")),
                           ("worried", ("worr", "fear", "afraid", "danger", "stress", "risk", "problem", "struggl")),
                           ("surprised", ("surpris", "shock", "suddenly", "incredibl", "amazing", "strange")),
                           ("happy", ("happy", "love", "joy", "win", "success", "best", "good", "enjoy")),
                           ("thinking", ("think", "why", "wonder", "maybe", "question", "idea"))):
        if has(line, *words):
            return emotion
    return "sly"


def motion_for(line):
    for motion, words in (("walk", ("walk", "went", "journey", "travel", "move")),
                          ("run", ("run", "ran", "race", "escape", "chase", "rush")),
                          ("jump", ("jump", "leap", "excit")),
                          ("shrug", ("nobody knows", "unclear", "unknown", "maybe", "perhaps")),
                          ("think", ("why", "think", "wonder", "how", "question")),
                          ("wave", ("hello", "goodbye", "subscribe", "comment", "tell me", "follow")),
                          ("cheer", ("win", "success", "celebrat", "great")),
                          ("facepalm", ("mistake", "wrong", "fail")),
                          ("shake_head", ("never", "not true", "myth")),
                          ("point_up", ("first", "remember", "important", "key", "secret"))):
        if has(line, *words):
            return motion
    return "explain"


def scene_for(line, i):
    """Returns the picture for one sentence."""
    emotion, motion = emotion_for(line), motion_for(line)
    number = re.search(r"\$?\d[\d,.]*(\s?%|\s?percent| million| billion| thousand| years?)?", line)
    percent = re.search(r"(\d+(?:\.\d+)?)\s?(?:%|percent)", line.lower())
    ratio = re.search(r"(\d+) (?:in|out of)(?: every)? (\d+)", line.lower())
    s = {}
    if ratio and int(ratio[2]):
        s = dict(background="crowd_grid", highlight_percent=100*int(ratio[1])/int(ratio[2]))
    elif percent and has(line, "people", "adults", "children", "kids", "students", "of us", "population"):
        s = dict(background="crowd_grid", highlight_percent=float(percent[1]))
    elif number and has(line, "stud", "paper", "research", "report", "books?"):
        s = dict(background="papers_flow", text=(number[0] + " " + ("studies" if has(line, "stud") else "reports")).strip(), cue=number[0])
    elif number:
        s = dict(background="title_card", text=number[0].strip(" .,"), cue=number[0].strip(" .,"),
                 icon="clock" if has(line, "year", "hour", "day", "minute") else "none")
    elif has(line, "world", "countr", "global", "africa", "europe", "asia", "america", "earth"):
        s = dict(background="world_map")
    elif has(line, "millions", "thousands", "crowd", "everyone", "population", "society"):
        s = dict(background="school_yard")
    elif has(line, "ancient", "ancestor", "evol", "stone age", "cave", "hunt", "tribe", "surviv", "prehistor"):
        s = dict(background="cave_camp",
                 characters=[person("caveman", .27, .80, .36, "sit_write", "three_quarter_right", "happy"),
                             person("caveman", .55, .93, .66, "sit_spear", "three_quarter_right", emotion)])
    elif has(line, "school", "class", "teacher", "student", "learn", "lesson", "exam"):
        s = dict(background="classroom",
                 characters=[person("kid_cap", .22, .80, .45, "sit_think", "three_quarter_right", "thinking"),
                             person("plain", .50, .89, .45, "sit_write", "three_quarter_right"),
                             person("plain", .71, .95, .45, "sit_write", "back"),
                             person("teacher", .84, .70, .55, "point", "three_quarter_left")])
    elif has(line, "scientist", "research", "stud", "experiment", "doctor", "discover"):
        s = dict(background="office", characters=[person("scientist", .57, .89, .72, "sit_read")])
    elif has(line, "family", "families", "parent", "child", "mother", "father", "home", "gene", "inherit"):
        s = dict(background="living_room",
                 characters=[person("orange_shirt", .35, .90, .6, "sit_jiggle", "front", "grin"),
                             person("orange_shirt", .65, .90, .6, "sit_jiggle", "front", "grin")])
    elif has(line, "sleep", "night", "dream", "bed", "tired"):
        s = dict(background="bedroom", characters=[person("plain", .4, .93, .6, "idle", "front", "sleepy")])
    elif has(line, "brain", "mind"):
        s = dict(background="title_card", icon="brain", characters=[prof("point", emotion, .3)])
    elif has(line, "heart", "love"):
        s = dict(background="title_card", icon="heart", characters=[prof(motion, "happy", .3)])
    if not s:
        # nothing specific: the professor acts out the sentence, on changing backgrounds
        bg = ("park", "title_card", "living_room", "park", "bedroom")[i % 5]
        if motion in ("walk", "run"):
            c = prof(motion, emotion, .2, "right", move_to_x=.65)
        else:
            c = prof(motion, emotion, (.5, .35, .65)[i % 3])
        s = dict(background=bg, characters=[c])
    return s


def write(title, text):
    lines = sentences(text)
    if not lines:
        raise SystemExit("The story is empty.")
    scenes = [dict(narration=line, **scene_for(line, i)) for i, line in enumerate(lines)]
    # end on the professor
    if "characters" in scenes[-1] and scenes[-1]["background"] == "park":
        scenes[-1]["characters"] = [prof("wave", "happy")]
    return dict(youtube_title=title, youtube_description=" ".join(lines[:2]), voice_direction="curious, warm storyteller",
                fact_check=["Check every number and claim in your story before publishing."], scenes=scenes)
