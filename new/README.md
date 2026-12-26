# Stickman Story Studio

A GitHub Actions/Python project for rendering original 2D stickman story videos.

## What is included

- Character rig with views, expressions, and a library of poses.
- Existing illustrated backgrounds and foreground props.
- Scene/storyboard generation.
- FFmpeg MP4 rendering (1920×1080 source canvas, 24 fps).
- Optional narration audio from `audio/<story-slug>.mp3`.
- Captions (`captions.srt`), voiceover text (`audio_prompt.txt`), YouTube metadata (`youtube.txt`), storyboard preview, character sheet, and quality report.
- GitHub Actions workflow in `.github/workflows/make-video.yml`.

## Run locally

Requirements: Python 3.12, FFmpeg, and packages in `requirements.txt`.

```bash
pip install -r requirements.txt
python -m bot.make_video "The Night He Disappeared" --mode storytelling --story "Paste your original story here."
```

For a quick storyboard-only preview:

```bash
python -m bot.make_video "The Night He Disappeared" --mode storytelling --preview --story "Paste your original story here."
```

Use `--mode explainer` to use the original educational/explainer scene selector.

## Run on GitHub

1. Upload the complete project while preserving its folders.
2. Open **Actions → Make stickman video → Run workflow**.
3. Enter a title and paste an original story.
4. Select `storytelling` for action/emotional stories, or `explainer` for educational explainers.
5. Run once with **preview_only** enabled to inspect the storyboard.
6. When satisfied, run again with preview disabled.
7. Download the `stickman-video` artifact from the completed workflow.

## Add narration

The first run creates `output/<story-slug>/audio_prompt.txt`. Generate narration with your chosen voice tool (for example Clipchamp), save it as:

`audio/<story-slug>.mp3`

Commit that audio file to the repository, then run the same workflow again. The renderer will include the audio and produce captions.

## Important current limitations

- The project is a deterministic Python/Pillow animation renderer, not a generative-AI video model.
- It does not automatically browse YouTube, detect trending videos, or copy other creators' videos. Research ideas manually and write original scripts.
- The action-story selector stages simple chase/confrontation/emotional beats using the existing pose library. It is not yet a full fight-choreography system with punches, impacts, debris, complex camera moves, or fluid character-to-character interaction.
- Backgrounds and character styles are drawn from the existing library. The new `channel` lead style uses the agreed three-spike hair, oval white head, large eyes, slim black body, and white sneakers; review the character sheet and storyboard preview before rendering a long video.
- Voiceover timing is estimated from narration and silence detection. Always review the final audio/video sync.
- `quality_report.txt` is a basic automated checklist, not a guarantee of story quality or factual accuracy.

## Recommended production workflow

Write a complete original story with a strong first-five-second hook, escalating stakes, clear character motivation, reversals, climax, and satisfying ending. Generate a storyboard preview first. Fix any repetitive backgrounds or mismatched actions, add narration, render, then watch the entire MP4 before publishing.


## New production upgrades in this build

- **Cinematic camera moves:** scene-level zoom and pan can be set in each scene's `camera` object. Storytelling mode now adds subtle alternating camera movement.
- **Optional music and sound effects:** place licensed background music at `audio/background_music.mp3`; optional named effects go in `assets/sfx/`. Missing effect files are skipped automatically.
- **Audio mixing:** narration, optional music, and available sound effects are mixed into the final video audio.
- **Story quality checks:** `story_quality.txt` flags basic hook, visual variety, and scene-structure issues.
- **Thumbnail guide:** `THUMBNAIL_GUIDE.md` explains how to turn the generated frame into a finished 1280×720 thumbnail.
- **Transitions module:** reusable crossfade helper is included for future transition rendering; current video render still uses direct scene cuts.

## Important limitations (read before relying on it)

This remains a deterministic 2D Pillow animation system. Camera moves are crop-based, not a 3D camera. Character motion is based on the existing pose library; complex hand-to-hand choreography and realistic physics are not included. Music/SFX are optional and require you to provide properly licensed files. There is no built-in AI script-writing service, voice cloning, YouTube trend research, or automatic thumbnail text design. The current GitHub workflow does not fetch audio assets from external services.
