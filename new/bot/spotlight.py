"""SPOTLIGHT add-on: show each thing at the moment it is talked about.

- headline writes itself on when its "cue" words are spoken, then gets underlined
- icons pop, map pins drop one by one, crowd members light up one by one
- loose papers fly into the pile, the campfire flickers
- the professor's mouth follows your voice file
- storyboard_preview.png and quality_report.txt
"""
import array, math, random, re, subprocess, textwrap
from PIL import Image, ImageDraw
from . import scenes
from .pen import Pen, W, H, SS, bezier, col

RATE = 12   # mouth changes per second


def loudness(path):
    """Voice loudness, 0..1, RATE values per second."""
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", "8000", "-f", "s16le", "-"])
    a = array.array("h", raw[:len(raw)//2*2])
    n = 8000//RATE
    rms = [math.sqrt(sum(v*v for v in a[i:i+n])/n) for i in range(0, len(a)-n+1, n)]
    top = sorted(rms)[int(len(rms)*.95)] if rms else 0
    return [min(1.0, r/top) if top else 0.0 for r in rms]


def mouth(voice, start, t, narration):
    """How open the mouth is. Without a voice file it flaps while the line is being read."""
    if voice is not None:
        i = int((start+t)*RATE)
        v = voice[i] if i < len(voice) else 0.0
        return v if v > .15 else 0.0
    if t > len(narration.split())/2.6:
        return 0.0
    return (.0, .8, .4, .9, .2, .6)[int(t*RATE) % 6]


def cue_time(spec, duration):
    """When the headline should start, from where the cue words sit in the sentence."""
    line = str(spec.get("narration", "")).lower()
    cue = str(spec.get("cue") or "").lower()
    at = line.find(cue) if cue else -1
    start = duration*at/max(1, len(line)) if at >= 0 else .12
    return max(.08, min(start, duration-1.2))


def ease_pop(u):
    u = max(0.0, min(1.0, u))
    return 1 + 2.7*(u-1)**3 + 1.7*(u-1)**2       # small overshoot


def overlay(pen, sc, t):
    d, bg = sc.duration, sc.bg
    at = cue_time(sc.spec, d)
    if bg == "cave_camp":
        r = random.Random(int(t*RATE))
        base = [(1420,925),(1415,850),(1455,865),(1450,790),(1495,835),(1520,720),(1535,815),(1575,780),(1575,855),(1610,835),(1590,925)]
        pen.poly([(x+r.uniform(-7,7), y+(r.uniform(-18,12) if y < 870 else 0)) for x, y in base], "fire", 4)
        for x, y in ((1360,890),(1350,935),(1430,975),(1540,985),(1635,955),(1665,900)):
            if y > 920:
                pen.ellipse(x, y, 64, 38, "stone", 5)
    if bg == "papers_flow":
        for side in (-1, 1):
            for k, (sx, sy, ex, ey) in enumerate(((470,420,110,640),(650,500,150,660),(520,570,220,680),(620,670,310,705))):
                u = (t*.8 + k*.27 + (.13 if side > 0 else 0)) % 1
                x, y = bezier((960+side*sx, sy), (960+side*(sx+ex)/2, sy-40), (960+side*ex, ey), 100)[int(u*100)]
                a = side*(1-u)*.6
                c, s = math.cos(a), math.sin(a)
                pen.poly([(x+i*c-j*s, y+i*s+j*c) for i, j in ((-38,-23),(38,-23),(38,23),(-38,23))], "white", 4)
    if bg == "world_map":
        for i, (lon, lat) in enumerate(scenes.PINS):
            u = (t - .15 - i*min(.3, d*.09))/.35
            if u > 0:
                x, y = 960 + lon*5.15, 640 - lat*6.6
                scenes.pin(pen, x, y - (1-ease_pop(u))*160)
    if bg == "crowd_grid":
        hot = sc.spec.get("_hot", [])
        shown = int(math.ceil(len(hot)*min(1.0, max(0.0, t-at*.5)/max(.6, d*.45))))
        for x, y, lean in hot[:shown]:
            scenes.hot_person(pen, x, y, lean)
    text = sc.headline
    if text:
        y = H*.5 if bg in ("title_card", "blank") and not sc.chars else H*.15
        u = (t-at)/min(.8, d*.4)
        if u > 0:
            width = pen.text(text, W/2, y, 125, max_width=W*.86, progress=u)
            v = (u-1.1)/.35
            if v > 0 and width:
                x0 = W/2 - width/2
                pts = bezier((x0, y+100), (W/2, y+82), (x0+width, y+96), 30)
                pen.line(pts[:max(2, int(len(pts)*min(1, v)))], 13, "orange")
    if sc.icon != "none":
        u = (t-at-.25)/.35
        if u > 0:
            scenes.icon(pen, sc.icon, W*.85, H*.76 if text else H*.45, ease_pop(u))


def preview(scene_list, path):
    """One picture of every scene (fully revealed) with its narration."""
    cols, tw, th, cap = 3, 640, 360, 90
    rows = math.ceil(len(scene_list)/cols)
    sheet = Image.new("RGB", (cols*tw, rows*(th+cap)), "white")
    d = ImageDraw.Draw(sheet)
    for i, sc in enumerate(scene_list):
        x, y = (i % cols)*tw, (i//cols)*(th+cap)
        sheet.paste(sc.frame(max(0, sc.duration-.05), 1.0).resize((tw, th)), (x, y))
        d.rectangle([x, y, x+tw-1, y+th+cap-1], outline=col("orange"), width=3)
        d.multiline_text((x+12, y+th+8), "\n".join(textwrap.wrap(f"{i+1}. {sc.spec['narration']}", 78)[:4]),
                         fill="black", font_size=17)
    sheet.save(path)


def report(board, ends, path):
    notes, start, prev, run = [], 0.0, None, 0
    first = board["scenes"][0]["narration"].lower()
    if re.match(r"\s*(hi|hello|hey|welcome|today)\b", first):
        notes.append("Scene 1 opens with a greeting. Open on the question or surprising fact instead.")
    for i, (s, end) in enumerate(zip(board["scenes"], ends), 1):
        if end-start > 5:
            notes.append(f"Scene {i} lasts {end-start:.1f}s. Split the sentence into two scenes.")
        if len(str(s.get("text") or "").split()) > 5:
            notes.append(f"Scene {i} has more than 5 words on screen. Shorten it.")
        if s.get("cue") and str(s["cue"]).lower() not in s["narration"].lower():
            notes.append(f"Scene {i}: cue '{s['cue']}' is not in the narration.")
        run = run+1 if s.get("background") == prev else 1
        prev = s.get("background")
        if run == 3:
            notes.append(f"Scenes {i-2}-{i} use the same background. Change one.")
        start = end
    path.write_text("QUALITY REPORT\n\n" + ("\n".join("- "+n for n in notes) if notes else "No problems found.") + "\n")
