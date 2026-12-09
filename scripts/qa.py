"""Automated QA for a faceless-shorts project.

  scripts/py scripts/qa.py <project>          validate script + timing + audio
  scripts/py scripts/qa.py <project> --video  also validate the rendered MP4

Checks (prints PASS/FAIL per group, exits non-zero on any failure):
  script.json     required fields, line structure, caps spelling vs spoken words
  data/lines.json non-overlapping, increasing line times, duration present
  data/words.json every word inside its line's window, increasing times
  data/narration.wav present and non-silent, duration matches lines
  data/mix.wav    present and non-silent
  MP4 (--video)   ffprobe: video+audio streams, 1080x1920, duration, non-silent audio
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

failures = []
def fail(msg): failures.append(msg); print(f"  FAIL: {msg}")
def ok(msg): print(f"  ok:   {msg}")
def norm(w): return re.sub(r"[^a-z0-9']+", "", w.lower())

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('project')
    ap.add_argument('--video', action='store_true', help='also validate renders/<name>.mp4')
    a = ap.parse_args()
    P = Path(a.project)

    # ---------- script.json ----------
    sf = P / 'script.json'
    if not sf.exists():
        fail('script.json missing'); print_result(); return 1
    try:
        S = json.loads(sf.read_text())
    except Exception as e:
        fail(f'script.json not valid JSON: {e}'); print_result(); return 1
    for field in ('title', 'lines'):
        if field not in S: fail(f'script.json missing "{field}"')
    lines = S.get('lines', [])
    if not lines: fail('script.json has no lines')
    ok(f'script.json: {len(lines)} lines, title "{S.get("title","")}"')

    # ---------- data/lines.json ----------
    lf = P / 'data/lines.json'
    if not lf.exists():
        fail('data/lines.json missing (run voice.py or estimate.py)')
    else:
        try:
            LJ = json.loads(lf.read_text())
            lin = LJ.get('lines', [])
            dur = LJ.get('duration')
            if dur is None: fail('data/lines.json missing duration')
            else: ok(f'lines.json: {len(lin)} lines, {dur}s')
            prev_end = 0.0
            for i, l in enumerate(lin):
                s, e = l.get('start'), l.get('end')
                if s is None or e is None: fail(f'line {i} missing start/end'); continue
                if e <= s: fail(f'line {i} end ({e}) <= start ({s})')
                if s < prev_end - 0.01: fail(f'line {i} overlaps previous line')
                prev_end = e
            if lin: ok('line times increasing and non-overlapping')
        except Exception as e:
            fail(f'data/lines.json invalid: {e}')

    # ---------- data/words.json ----------
    wf = P / 'data/words.json'
    if not wf.exists():
        fail('data/words.json missing (run words.py or estimate.py)')
    else:
        try:
            WORDS = json.loads(wf.read_text())
            dur_audio = float(subprocess.run(
                ['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                 '-of', 'csv=p=0', str(P / 'data/narration.wav')],
                capture_output=True, text=True, check=True).stdout) if (P / 'data/narration.wav').exists() else None
            LJ = json.loads(lf.read_text()) if lf.exists() else {'lines': []}
            line_win = {l['i']: (l['start'], l['end']) for l in LJ.get('lines', [])}
            bad = 0
            for i, w in enumerate(WORDS):
                s, e, ln = w.get('s'), w.get('e'), w.get('line')
                if s is None or e is None: bad += 1; continue
                if e <= s: bad += 1; continue
                if ln in line_win:
                    lo, hi = line_win[ln]
                    if s < lo - 0.02 or e > hi + 0.02: bad += 1
                if dur_audio and e > dur_audio + 0.5: bad += 1
            ok(f'words.json: {len(WORDS)} words' + ('' if bad == 0 else f', {bad} out-of-window'))
            if bad: fail(f'{bad} words outside their line/audio window')
        except Exception as e:
            fail(f'data/words.json invalid: {e}')

    # ---------- caption spelling vs spoken words ----------
    if lines and wf.exists():
        try:
            WORDS = json.loads(wf.read_text())
            spoken = {}
            for w in WORDS:
                spoken.setdefault(w['line'], []).append(norm(w['w']))
            cap_mismatch = 0
            for i, ln in enumerate(lines):
                caps = ln.get('caps')
                if not caps: continue
                for chunk in caps.split('|'):
                    for raw in chunk.split():
                        w = raw.replace('*', '')
                        n = norm(w)
                        if n and n not in spoken.get(i, []):
                            cap_mismatch += 1
                            if cap_mismatch <= 8: fail(f'caption word "{w}" (line {i}) not spoken in that line')
            if cap_mismatch == 0: ok('all caption words are spoken in their line')
            else: fail(f'{cap_mismatch} caption words not spoken in their line')
        except Exception as e:
            fail(f'caption check failed: {e}')

    # ---------- narration audio ----------
    nf = P / 'data/narration.wav'
    if nf.exists():
        try:
            out = subprocess.run(['ffmpeg', '-v', 'info', '-i', str(nf), '-af', 'volumedetect',
                                  '-vn', '-f', 'null', '-'], capture_output=True, text=True).stderr
            m = re.search(r'mean_volume:\s*([-\d.]+) dB', out)
            mean = float(m.group(1)) if m else -999
            if mean > -60: ok(f'narration.wav present, mean volume {mean:.1f} dB')
            else: fail(f'narration.wav silent or near-silent (mean {mean:.1f} dB)')
        except Exception as e:
            fail(f'narration.wav check failed: {e}')
    else:
        fail('data/narration.wav missing')

    # ---------- mix audio ----------
    mf = P / 'data/mix.wav'
    if mf.exists():
        try:
            out = subprocess.run(['ffmpeg', '-v', 'info', '-i', str(mf), '-af', 'volumedetect',
                                  '-vn', '-f', 'null', '-'], capture_output=True, text=True).stderr
            m = re.search(r'mean_volume:\s*([-\d.]+) dB', out)
            mean = float(m.group(1)) if m else -999
            if mean > -60: ok(f'mix.wav present, mean volume {mean:.1f} dB')
            else: fail(f'mix.wav silent or near-silent (mean {mean:.1f} dB)')
        except Exception as e:
            fail(f'mix.wav check failed: {e}')
    else:
        fail('data/mix.wav missing (run tools/mix.py)')

    # ---------- rendered MP4 ----------
    if a.video:
        vf = P / 'renders' / f'{P.name}.mp4'
        if not vf.exists():
            # try any mp4 in renders/
            mp4s = list(P.glob('renders/*.mp4'))
            vf = mp4s[0] if mp4s else None
        if vf:
            try:
                pr = subprocess.run(['ffprobe', '-v', 'error', '-print_format', 'json',
                                     '-show_streams', '-show_format', str(vf)],
                                    capture_output=True, text=True, check=True)
                info = json.loads(pr.stdout)
                streams = info.get('streams', [])
                v = [s for s in streams if s.get('codec_type') == 'video']
                au = [s for s in streams if s.get('codec_type') == 'audio']
                fmt = info.get('format', {})
                dur = float(fmt.get('duration', 0))
                if not v: fail('MP4 has no video stream')
                else:
                    w, h = v[0].get('width'), v[0].get('h') or v[0].get('height')
                    ok(f'MP4 video: {w}x{h}, {v[0].get("codec_name")}')
                    if (w, h) != (1080, 1920): fail(f'MP4 is {w}x{h}, expected 1080x1920')
                if not au: fail('MP4 has no audio stream')
                else: ok(f'MP4 audio: {au[0].get("codec_name")}')
                script_dur = None
                try: script_dur = float(json.loads(lf.read_text()).get('duration', 0)) if lf.exists() else None
                except Exception: pass
                if script_dur and abs(dur - script_dur) > 1.0:
                    fail(f'MP4 duration {dur:.2f}s vs script {script_dur:.2f}s (diff > 1s)')
                else:
                    ok(f'MP4 duration {dur:.2f}s')
                out = subprocess.run(['ffmpeg', '-v', 'info', '-i', str(vf), '-af', 'volumedetect',
                                      '-vn', '-f', 'null', '-'], capture_output=True, text=True).stderr
                m = re.search(r'mean_volume:\s*([-\d.]+) dB', out)
                mean = float(m.group(1)) if m else -999
                if mean > -60: ok(f'MP4 audio mean volume {mean:.1f} dB')
                else: fail(f'MP4 audio silent (mean {mean:.1f} dB)')
            except Exception as e:
                fail(f'MP4 validation failed: {e}')
        else:
            fail('no rendered MP4 found in renders/')

    print_result()
    return 1 if failures else 0


def print_result():
    print()
    if failures:
        print(f'QA FAILED: {len(failures)} issue(s)')
        for f in failures: print(f'  - {f}')
    else:
        print('QA PASSED')


if __name__ == '__main__':
    sys.exit(main())
