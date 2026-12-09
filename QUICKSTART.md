# Faceless Shorts — Quick Start

End-to-end: one-time setup → pick a style → write the script → time it → draw the shots → QA → render MP4.

Run every command from `~/.claude/skills/faceless-shorts` (the SKILL folder). Set `CHROME=/usr/lib/chromium/chromium`
(or the path to your Chrome/Chromium) and `FACELESS_HOME` if you want the models elsewhere.

## 1. One-time setup

```bash
export CHROME=/usr/lib/chromium/chromium
bash scripts/setup.sh        # wait for "All set" (~900 MB of free downloads, once)
bash scripts/selftest.sh     # wait for "SELFTEST PASSED" (every style renders a clip)
```

## 2. Create a project from a style

```bash
bash scripts/new_video.sh inside-out my-short   # ~/faceless-shorts/my-short/
# styles available: deep-dive night-file inside-out stick-story paper-atlas tall-tale
cd ~/faceless-shorts/my-short
```

Read `styles/inside-out/STYLE.md`, then open `script.json` and `src/shots.js`.

## 3. Write the script (`script.json`)

One line = one cut. Caption chunks use `|` between chunks and `*` on the single yellow word:

```json
{
  "title": "What If You Swallow Gum?",
  "voice": "am_michael",
  "speed": 1.0,
  "lead": 0.4,
  "outro": 0.9,
  "gap": 0.28,
  "music": "bed",
  "sources": ["Mayo Clinic ..."],
  "lines": [
    { "text": "What happens if you swallow your gum?", "caps": "WHAT *HAPPENS | IF YOU *SWALLOW | YOUR *GUM?" },
    { "text": "Well, it slides down your throat and lands right in your stomach,", "caps": "WELL, IT *SLIDES | DOWN YOUR *THROAT | RIGHT IN YOUR *STOMACH" }
  ]
}
```

## 4. Time it (AI voice)

```bash
scripts/py scripts/voice.py .          # data/narration.wav + data/lines.json
scripts/py scripts/words.py .          # data/words.json
# captions-only (no voice): scripts/py scripts/estimate.py .
```

## 5. Draw the shots (`src/shots.js`)

One shot per line with `cut(i)` (picture changes just before the line) and `Wd('word', line)` to land a reveal on a spoken
word. Every cut gets an automatic punch-in + white flash + whoosh; add your own effect cues with `cue(t, type)`.

```js
const st = cut(1), arrive = Wd('stomach', 1) - st + 0.15;
add({ id: 'S02', at: st, cam: [540, 1050], zoom: 0.3,
  draw(lt, d, t) {
    K.xray(t);
    const [gx, gy] = K.foodAt(eio(seg(lt, 0.15, arrive)));
    K.man({ x: 540, y: 1120, s: 1.5, xray: true, mouth: 'o', eyes: 'wide', inside: [gx, gy, lt * 2] });
  } });
cue(st, 'whoosh'); cue(st + arrive, 'plop');
```

## 6. QA (never ship a frame you haven't looked at)

```bash
node tools/capture.mjs check            # must print CHECK OK
node tools/capture.mjs cues             # data/cues.json
scripts/py tools/mix.py .               # data/mix.wav
node tools/capture.mjs sheet review/all.jpg 0.5 10   # contact sheet: read it
scripts/py scripts/qa.py .              # automated script/timing/audio QA
```

Then render and validate the MP4:

```bash
node tools/capture.mjs video renders/my-short.mp4
scripts/py scripts/qa.py . --video      # MP4: video+audio, 1080x1920, duration, non-silent
```

Or with the unified CLI:

```bash
node ../../.claude/skills/faceless-shorts/scripts/fs.js qa ~/faceless-shorts/my-short --video
```

## 7. Deliver

Open `renders/my-short.mp4`. Also produce a share copy and a cover frame:

```bash
ffmpeg -i renders/my-short.mp4 -c:v libx264 -crf 21 -preset slow -c:a aac -b:a 160k -movflags +faststart share.mp4
node tools/capture.mjs frames review/cover "12.3"
```

Give the user the MP4, a title, a caption and 5-8 hashtags.
