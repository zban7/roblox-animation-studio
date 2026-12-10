import {mkdir, writeFile} from 'node:fs/promises';
import {dirname, join} from 'node:path';
import {fileURLToPath} from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const output = join(root, 'public', 'audio', 'video17-private-ambience.wav');
const sampleRate = 48_000;
const seconds = 10;
const samples = sampleRate * seconds;
const pcm = Buffer.alloc(samples * 4);
const cues = [
  {time: 0.06, frequency: 174.61, gain: 0.11, decay: 5.6},
  {time: 3.84, frequency: 523.25, gain: 0.055, decay: 0.65},
  {time: 4.03, frequency: 659.25, gain: 0.048, decay: 0.82},
  {time: 7.0, frequency: 783.99, gain: 0.04, decay: 0.42},
  {time: 7.16, frequency: 987.77, gain: 0.028, decay: 0.56},
];
for (let i = 0; i < samples; i++) {
  const t = i / sampleRate;
  const fadeIn = Math.min(1, t / 0.8);
  const fadeOut = Math.min(1, Math.max(0, (seconds - t) / 0.9));
  let value = (Math.sin(2 * Math.PI * 55 * t) * 0.018 + Math.sin(2 * Math.PI * 82.41 * t) * 0.008) * fadeIn * fadeOut;
  const reveals = Math.max(0, Math.min(1, (t - 4.35) / 0.9));
  value += reveals * (Math.sin(2 * Math.PI * 110 * t) * 0.012 + Math.sin(2 * Math.PI * 164.81 * t) * 0.006);
  for (const cue of cues) {
    const age = t - cue.time;
    if (age >= 0) value += cue.gain * Math.exp(-age * cue.decay) * Math.sin(2 * Math.PI * cue.frequency * age);
  }
  const sample = Math.max(-0.84, Math.min(0.84, value));
  pcm.writeInt16LE(Math.round(sample * 32767), i * 4);
  pcm.writeInt16LE(Math.round(sample * 32767), i * 4 + 2);
}
const header = Buffer.alloc(44);
header.write('RIFF', 0); header.writeUInt32LE(36 + pcm.length, 4); header.write('WAVE', 8);
header.write('fmt ', 12); header.writeUInt32LE(16, 16); header.writeUInt16LE(1, 20);
header.writeUInt16LE(2, 22); header.writeUInt32LE(sampleRate, 24); header.writeUInt32LE(sampleRate * 4, 28);
header.writeUInt16LE(4, 32); header.writeUInt16LE(16, 34); header.write('data', 36); header.writeUInt32LE(pcm.length, 40);
await mkdir(dirname(output), {recursive: true});
await writeFile(output, Buffer.concat([header, pcm]));
console.log(JSON.stringify({output, seconds, sampleRate, cues: cues.length}));
