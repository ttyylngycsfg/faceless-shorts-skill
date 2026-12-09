# Faceless Shorts: a free Claude skill

Narrated faceless shorts (YouTube Shorts, TikTok, Reels) made 100% in code on your own computer: script, AI voice,
word-synced captions, animation, sound effects and music, rendered to MP4. No AI video, no API keys, no credits.

## Styles (each has a style sheet, a style guide and a finished example project)

1. **Deep Dive 3D** (flagship): Zack D. Films-like 3D "What happens if…?" explainers. Example: *What happens if you hold your breath?*
2. **Night File 3D**: unsolved mysteries and true crime in dark 3D rooms. Example: *The man who jumped out of a plane* (D.B. Cooper).
3. **Inside Out**: flat 2D x-ray explainers. Example: *What if you swallow gum?*
4. **Stick Story**: stick-figure survival steps. Example: *What if the power went out for 3 days?*
5. **Paper Atlas**: history in cut paper and maps. Example: *How one bakery burned down London*.
6. **Tall Tale 3D**: funny true stories, flat 2D cartoon people in a sunny 3D world. Example: *The girl who was mailed to grandma*.

## How it works

`script.json` → Kokoro voice (local, free) → Whisper word timings (local, free) → shots drawn in code, each cut and caption
placed on its word → procedural sound + music → headless Chrome captures every frame → ffmpeg renders the MP4.
Claude checks a contact sheet of the whole video before you ever see it, and automated QA (`scripts/qa.py`) validates the
script, captions, timing, audio and the final MP4.

Optional: when you ask, Claude uploads the finished short to your YouTube channel through Zapier (it confirms title,
visibility and category first).

## Needs

Node.js 22+, ffmpeg, Google Chrome (or Chromium), Python 3.10+, ~900 MB free disk for the voice and Whisper models.
Claude installs what's missing.

## Install

Put this folder at `~/.claude/skills/faceless-shorts/`, then:

```bash
cd ~/.claude/skills/faceless-shorts
bash scripts/setup.sh     # prints "All set" when Node/ffmpeg/Chrome/Python/models are ready
bash scripts/selftest.sh  # prints "SELFTEST PASSED" when every style renders a clip
```

Then start a new session and ask:

> "Make a Deep Dive 3D short: what happens if you crack your knuckles?"

## Layout

- `SKILL.md` — what Claude follows (intake, plan, build, QA, deliver, YouTube via Zapier)
- `scripts/` — `setup.sh`, `selftest.sh`, `new_video.sh`, `voice.py`, `words.py`, `estimate.py`, `qa.py`, `fs.js` (unified CLI), `py`
- `styles/<style>/` — `style-sheet.png`, `STYLE.md` (rules + engine manual), `example/` (a complete project that renders as-is)

## Test video

A complete test video produced with the upgraded skill is available on GoFile:

**Share URL:** https://gofile.io/d/1XV9oGQR

It is a 32-second Inside Out-style faceless short ("What Happens If You Crack Your Knuckles?") demonstrating word-synced captions, animated shots, narration, sound effects and music — rendered to MP4 and validated end-to-end by the skill's QA module.

## Licenses

The code, stories, drawings and sound are original and free to use in your videos. Inter font: SIL Open Font License 1.1.
Installed on first use: Kokoro-82M (Apache-2.0) via kokoro-onnx (MIT), faster-whisper + Whisper small.en (MIT), numpy,
scipy.
