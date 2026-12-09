// faceless-shorts unified CLI.
//   node scripts/fs.js <command> [args]     (run from the SKILL folder)
// Commands wrap the existing scripts and add validation + --help.
import { spawnSync } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const SKILL = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const HELP = `faceless-shorts CLI
Usage: node scripts/fs.js <command> [args]

project commands run inside <project>/ and need the project set up first
  (scripts/py scripts/voice.py . && scripts/py scripts/words.py .).

Global:
  setup                      one-time environment setup (scripts/setup.sh)
  selftest [--no-voice]      prove the pipeline on every style (scripts/selftest.sh)

Project (run from SKILL folder, <project> = ~/faceless-shorts/<name>):
  new <style> <name> [--dir <parent>]   copy a style example into a new project
  voice <project> [--voice V] [--speed N]  Kokoro narration -> data/narration.wav
  words <project> [--audio FILE]         Whisper word timings -> data/words.json
  estimate <project> [--wps N]           no-voice estimated timing
  check <project>                        capture.mjs check (boot + draw every frame)
  cues <project>                         write data/cues.json from shots
  mix <project>                          voice + music + effects -> data/mix.wav
  sheet <project> [out] [step] [cols]    contact sheet review/<out>
  frames <project> <outdir> <t,t,...>    full-size frames at those times
  video <project> <out.mp4> [start end] [--draft]  render the MP4
  qa <project> [--video]                 automated QA (scripts/qa.py)
  preview <project>                      serve the project and print a URL

Examples:
  node scripts/fs.js new inside-out my-short
  node scripts/fs.js voice ~/faceless-shorts/my-short
  node scripts/fs.js words ~/faceless-shorts/my-short
  node scripts/fs.js qa ~/faceless-shorts/my-short --video
`;

const PY = path.join(SKILL, 'scripts', 'py');
function sh(cmd, args, { cwd = SKILL, stdin = 'pipe' } = {}) {
  const [bin, ...rest] = cmd.split(' ');
  const r = spawnSync(bin, rest.concat(args), { cwd, stdio: ['pipe', 'inherit', 'inherit'], encoding: 'utf8' });
  if (stdin === 'pipe' && r.stdin && r.stdin.end) {}
  return r.status;
}

const [cmd, ...args] = process.argv.slice(2);
if (!cmd || cmd === 'help' || cmd === '--help' || cmd === '-h') {
  console.log(HELP); process.exit(0);
}

const projectIdx = args.findIndex((a) => a.startsWith('/') || a.startsWith('~') || a.startsWith('./') || a.startsWith('../'));
const project = projectIdx >= 0 ? args[projectIdx] : null;
const rest = args.filter((_, i) => i !== projectIdx);

function runProject(sub, extra = []) {
  if (!project) { console.error('error: <project> folder required'); process.exit(2); }
  const dir = path.resolve(project);
  const code = sh(sub, extra, { cwd: dir });
  process.exit(code === 0 ? 0 : 1);
}

try {
  switch (cmd) {
    case 'setup': process.exit(sh('bash', ['scripts/setup.sh']) === 0 ? 0 : 1);
    case 'selftest': process.exit(sh('bash', ['scripts/selftest.sh', ...rest]) === 0 ? 0 : 1);
    case 'new': {
      if (rest.length < 2) { console.error('usage: fs new <style> <name> [--dir <parent>]'); process.exit(2); }
      process.exit(sh('bash', ['scripts/new_video.sh', ...rest]) === 0 ? 0 : 1);
    }
    case 'voice': runProject('scripts/py', ['scripts/voice.py', '.', ...rest]);
    case 'words': runProject('scripts/py', ['scripts/words.py', '.', ...rest]);
    case 'estimate': runProject('scripts/py', ['scripts/estimate.py', '.', ...rest]);
    case 'check': runProject('node', ['tools/capture.mjs', 'check']);
    case 'cues': runProject('node', ['tools/capture.mjs', 'cues']);
    case 'mix': runProject('scripts/py', ['tools/mix.py', '.']);
    case 'sheet': runProject('node', ['tools/capture.mjs', 'sheet', 'review/all.jpg', ...rest]);
    case 'frames': runProject('node', ['tools/capture.mjs', 'frames', ...rest]);
    case 'video': runProject('node', ['tools/capture.mjs', 'video', ...rest]);
    case 'qa': runProject('scripts/py', ['scripts/qa.py', '.', ...rest]);
    case 'preview': runProject('node', ['tools/capture.mjs', 'preview']);
    default:
      console.error(`error: unknown command "${cmd}"`); console.log(HELP); process.exit(2);
  }
} catch (e) {
  console.error('error:', e.message); process.exit(1);
}
