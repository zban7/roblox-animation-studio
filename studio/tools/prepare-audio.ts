import {execFileSync} from 'node:child_process';
import {mkdirSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {audio} from '../src/assets.ts';

const sources: Record<keyof typeof audio, string> = {
  step: 'step_concrete/footstep_concrete_000.ogg',
  notice: 'alert/question_001.ogg',
  pick: 'pick/handleSmallLeather.ogg',
};
const input = new URL('../../skills/roblox-engine/engine/assets/sfx/', import.meta.url);
const output = new URL('../public/', import.meta.url);
mkdirSync(new URL('audio/', output), {recursive: true});

for (const cue of Object.keys(sources) as (keyof typeof audio)[]) {
  execFileSync(process.env.FFMPEG ?? 'ffmpeg', [
    '-nostdin', '-v', 'error', '-y', '-i', fileURLToPath(new URL(sources[cue], input)),
    fileURLToPath(new URL(audio[cue], output)),
  ], {stdio: 'inherit'});
}
