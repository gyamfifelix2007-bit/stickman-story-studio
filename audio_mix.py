"""Optional voice/music/SFX mixing helpers. Requires FFmpeg."""
from pathlib import Path
import subprocess

def mix_audio(voice, music, cues, duration, output):
    """Mix narration, optional music and timestamped SFX cues into one AAC file."""
    inputs, filters, labels = [], [], []
    input_index = 0
    if voice and Path(voice).exists():
        inputs += ["-i", str(voice)]
        filters.append(f"[{input_index}:a]aresample=48000,volume=1.0[voice]")
        labels.append("[voice]")
        input_index += 1
    if music and Path(music).exists():
        inputs += ["-stream_loop", "-1", "-i", str(music)]
        filters.append(f"[{input_index}:a]aresample=48000,volume=0.16,atrim=0:{duration},afade=t=in:st=0:d=2,afade=t=out:st={max(0,duration-3)}:d=3[music]")
        labels.append("[music]")
        input_index += 1
    for i, cue in enumerate(cues or []):
        path = cue.get("file")
        at = max(0.0, float(cue.get("time", 0)))
        if path and Path(path).exists():
            inputs += ["-i", str(path)]
            delay = int(at * 1000)
            filters.append(f"[{input_index}:a]aresample=48000,volume=0.55,adelay={delay}|{delay}[sfx{i}]")
            labels.append(f"[sfx{i}]")
            input_index += 1
    if not labels:
        return voice
    if len(labels) == 1:
        filters.append(f"{labels[0]}atrim=0:{duration},apad=pad_dur=0.2[out]")
    else:
        filters.append("".join(labels) + f"amix=inputs={len(labels)}:duration=longest:dropout_transition=2,alimiter=limit=0.95,atrim=0:{duration}[out]")
    cmd = ["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(filters), "-map", "[out]", "-c:a", "aac", "-b:a", "192k", str(output)]
    subprocess.run(cmd, check=True)
    return Path(output)
