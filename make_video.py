"""python -m bot.make_video "My story title"  ->  output/<title>/ with video, audio prompt and extras."""
import argparse, json, math, random, re, shutil, subprocess, textwrap
from pathlib import Path
from PIL import Image
from . import scenes, sheet, spotlight, story, action_story, camera, audio_mix, sound_design, transitions, story_quality
from .character import draw_person, VIEWS, STYLES, EMOTIONS, MOTIONS
from .pen import Pen, W, H, SS, ROOT

FPS = 24          # video frame rate
STEP = 2          # new drawing every 2nd frame, like hand animation
WPS = 2.5         # narration words per second, used until real audio exists


def slug(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:70] or "story"


def num(d, key, default, lo, hi):
    try:
        return max(lo, min(hi, float(d.get(key, default))))
    except (TypeError, ValueError):
        return default


def pick(value, allowed, default):
    return value if value in allowed else default


def find_audio(name):
    for ext in ("mp3", "m4a", "wav", "mp4"):
        p = ROOT / "audio" / f"{name}.{ext}"
        if p.exists():
            return p


def audio_length(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)])
    return float(out)


def pauses(path):
    log = subprocess.run(["ffmpeg", "-i", str(path), "-af", "silencedetect=noise=-35dB:d=0.18", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    a = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", log)]
    b = [float(x) for x in re.findall(r"silence_end: (-?[\d.]+)", log)]
    return [(s+e)/2 for s, e in zip(a, b)]


def timings(items, audio):
    """Scene end times in seconds. With real audio, cuts snap to the pauses in the voice."""
    if not audio:
        t, ends = 0.0, []
        for s in items:
            t += max(1.4, len(s["narration"].split())/WPS + .25)
            ends.append(t)
        return ends
    total = audio_length(audio)
    weights = [len(s["narration"]) + 8 for s in items]
    quiet, ends, acc, last = pauses(audio), [], 0, 0.0
    for w in weights[:-1]:
        acc += w
        guess = total*acc/sum(weights)
        near = [q for q in quiet if abs(q-guess) < 1.2 and q > last+.6]
        cut = min(near, key=lambda q: abs(q-guess)) if near else max(guess, last+.6)
        ends.append(cut)
        last = cut
    return ends + [max(total, last+.6)]


class Scene:
    def __init__(self, spec, index, customs, duration=3.0, start=0.0, voice=None, fx=True):
        rnd = random.Random(1000+index)
        back = Image.new("RGB", (W*SS, H*SS), "white")
        front = Image.new("RGBA", (W*SS, H*SS), (0, 0, 0, 0))
        bg = pick(spec.get("background"), scenes.BACKGROUNDS, "blank")
        bp, fp = Pen(back), Pen(front)
        spec = dict(spec, _spotlight=fx)
        self.spec, self.fx, self.bg = spec, fx, bg
        self.duration, self.start, self.voice = duration, start, voice
        getattr(scenes, bg)(bp, fp, rnd, spec)
        for p in spec.get("props") or []:
            if isinstance(p, dict):
                scenes.shape(bp, p)
        text = str(spec.get("text") or "").strip()
        icon = pick(spec.get("icon"), scenes.ICONS, "none")
        chars = [c for c in (spec.get("characters") or []) if isinstance(c, dict)][:12]
        self.headline, self.icon = text, icon
        if text and not fx:
            y = H*.5 if bg in ("title_card", "blank") and not chars else H*.15
            fp.text(text, W/2, y, 125, max_width=W*.86)
        if icon != "none" and not fx:
            scenes.icon(fp, icon, W*.85, H*.76 if text else H*.45)
        self.back, self.front = back, front
        self.has_front = front.getbbox() is not None
        self.chars, self.customs = chars, customs

    def frame(self, t, progress):
        im = self.back.copy()
        pen = Pen(im)
        for i, c in enumerate(self.chars):
            x = num(c, "x", .5, -.2, 1.2)
            x += (num(c, "move_to_x", x, -.2, 1.2) - x)*progress
            name = str(c.get("motion", "idle"))
            talk = 0.0
            if self.fx and c.get("style") == "professor" and progress < .999:
                talk = spotlight.mouth(self.voice, self.start, t, self.spec["narration"])
            keys = self.customs.get(name)
            draw_person(pen, x*W, num(c, "ground", .93, .2, 1.3)*H, num(c, "size", .6, .12, .85)*H,
                        style=pick(c.get("style"), STYLES, "plain"), view=pick(c.get("view"), VIEWS, "front"),
                        emotion=pick(c.get("emotion"), EMOTIONS, None),
                        motion=pick(name, MOTIONS, "idle"), t=t + i*.37,
                        keyframes=keys if isinstance(keys, list) and keys and all(isinstance(k, dict) for k in keys) else None,
                        shadow=False, talk=talk)
        if self.has_front:
            im.paste(self.front, (0, 0), self.front)
        if self.fx:
            spotlight.overlay(pen, self, t)
        im = im.reduce(SS)
        return camera.apply_camera(im, self.spec.get('camera'), progress)


def build(board, ends, audio, fx):
    customs = board.get("custom_motions") if isinstance(board.get("custom_motions"), dict) else {}
    voice = spotlight.loudness(audio) if audio and fx else None
    starts = [0.0] + ends[:-1]
    return (Scene(s, i, customs, e-b, b, voice, fx) for i, (s, b, e) in enumerate(zip(board["scenes"], starts, ends)))


def render(board, ends, audio, out, fx=True):
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if audio:
        cmd += ["-i", str(audio), "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    frame_no, start = 0, 0.0
    for i, (scene, end) in enumerate(zip(build(board, ends, audio, fx), ends)):
        last, data = round(end*FPS), None
        first = frame_no
        while frame_no < last:
            if data is None or (frame_no-first) % STEP == 0:
                t = (frame_no-first)/FPS
                data = scene.frame(t, min(1.0, t/max(.1, end-start))).tobytes()
            proc.stdin.write(data)
            frame_no += 1
        start = end
        print(f"scene {i+1}/{len(board['scenes'])} done", flush=True)
    proc.stdin.close()
    if proc.wait():
        raise SystemExit("ffmpeg failed")


def stamp(t):
    ms = int(round(t*1000))
    return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"


def write_texts(board, ends, title, name, out):
    lines = [s["narration"].strip() for s in board["scenes"]]
    chunks, cur = [], ""
    for line in lines:
        if cur and len(cur)+len(line) > 1800:
            chunks.append(cur)
            cur = ""
        cur = (cur + " " + line).strip()
    chunks.append(cur)
    doc = [f"CLIPCHAMP AUDIO PROMPT - {title}", "",
           "SETTINGS (choose these in Clipchamp > Record & create > Text to speech)",
           "  Language: English",
           "  Voice: a calm, friendly narrator (preview a few and keep the same one for your channel)",
           "  Speed: 1.0x    Pitch: default",
           f"  Tone wanted: {board.get('voice_direction', 'curious, warm, clear')}", "",
           f"SAVE THE AUDIO AS: {name}.mp3  (upload it to the audio folder, then run the bot again)", ""]
    for i, c in enumerate(chunks, 1):
        doc += [f"===== PASTE BLOCK {i} of {len(chunks)} (copy only the text under this line) =====", c, ""]
    (out/"audio_prompt.txt").write_text("\n".join(doc))
    start, srt = 0.0, []
    for i, (line, end) in enumerate(zip(lines, ends), 1):
        srt.append(f"{i}\n{stamp(start)} --> {stamp(end)}\n{textwrap.fill(line, 42)}\n")
        start = end
    (out/"captions.srt").write_text("\n".join(srt))
    facts = "\n".join(f"- {f}" for f in board.get("fact_check", [])) or "- none listed"
    (out/"youtube.txt").write_text(f"TITLE\n{board.get('youtube_title', title)}\n\nDESCRIPTION\n{board.get('youtube_description', '')}\n\n"
                                   f"CHECK THESE FACTS BEFORE PUBLISHING\n{facts}\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("title")
    ap.add_argument("--story", default="", help="your story text")
    ap.add_argument("--preview", action="store_true", help="only make the storyboard picture, no video")
    ap.add_argument("--plain", action="store_true", help="turn the Spotlight add-on off")
    ap.add_argument("--mode", choices=("storytelling", "explainer"), default="storytelling",
                    help="storytelling uses action-first scene selection; explainer uses the original educational selector")
    a = ap.parse_args()
    if not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg is not installed")
    name = slug(a.title)
    saved = ROOT/"stories"/f"{name}.json"
    written = ROOT/"stories"/f"{name}.txt"
    text = a.story.strip()
    if not text and written.exists():
        text = written.read_text()
    if text:
        board = (action_story.write(a.title, text) if a.mode == "storytelling" else story.write(a.title, text))
        saved.parent.mkdir(exist_ok=True)
        saved.write_text(json.dumps(board, indent=1))
    elif saved.exists():
        board = story.parse(saved.read_text())
        print("Using saved storyboard", saved.name)
    else:
        raise SystemExit(f"No story yet. Type it in the story box, or add stories/{name}.txt")
    out = ROOT/"output"/name
    out.mkdir(parents=True, exist_ok=True)
    audio = find_audio(name)
    ends = timings(board["scenes"], audio)
    write_texts(board, ends, a.title, name, out)
    quality_notes = story_quality.inspect(board)
    (out/"story_quality.txt").write_text("STORY QUALITY CHECK\\n\\n" + "\\n".join("- " + n for n in quality_notes) + "\\n")
    (out/"storyboard.json").write_text(json.dumps(board, indent=1))
    spotlight.report(board, ends, out/"quality_report.txt")
    spotlight.preview(list(build(board, ends, audio, not a.plain)), out/"storyboard_preview.png")
    if a.preview:
        print("Preview ready:", out)
        return
    video = out/f"{name}.mp4"
    music = ROOT/"audio"/"background_music.mp3"
    cues = sound_design.cues_for(board, ends, ROOT/"assets"/"sfx")
    mixed = out/"mixed_audio.m4a"
    final_audio = audio_mix.mix_audio(audio, music if music.exists() else None, cues, ends[-1], mixed) if (audio or music.exists() or cues) else None
    render(board, ends, final_audio, video, not a.plain)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(max(0, ends[0]-.1)), "-i", str(video), "-frames:v", "1", str(out/"thumbnail.png")], check=True)
    sheet.make(out/"character_sheet.png")
    print("Finished:", out, "(with your voice)" if audio else "(silent - add audio and run again)")


if __name__ == "__main__":
    main()
