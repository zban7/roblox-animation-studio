import {execFileSync} from 'node:child_process';

export function mediaDuration(input: string) {
  let result: string;
  try {
    result = execFileSync(process.env.FFPROBE ?? 'ffprobe', [
      '-v', 'error', '-protocol_whitelist', 'file,pipe', '-select_streams', 'a:0', '-show_entries', 'stream=duration:format=duration',
      '-of', 'json', '-i', input,
    ], {encoding: 'utf8', timeout: 30000, stdio: ['ignore', 'pipe', 'pipe']});
  } catch {
    throw new Error('FFprobe não conseguiu ler a mídia');
  }
  const {streams, format} = JSON.parse(result);
  const streamDuration = Number(streams?.[0]?.duration);
  const duration = Number.isFinite(streamDuration) && streamDuration > 0
    ? streamDuration : Number(format?.duration);
  if (!streams?.length || !Number.isFinite(duration) || duration <= 0) {
    throw new Error('A fonte precisa ter uma faixa de áudio com duração conhecida');
  }
  return duration;
}

export function convertAudio(input: string, output: string, format: 'review' | 'transcription') {
  const args = format === 'review'
    ? ['-ac', '2', '-ar', '48000', '-c:a', 'pcm_s16le']
    : ['-ac', '1', '-ar', '16000', '-c:a', 'flac'];
  try {
    execFileSync(process.env.FFMPEG ?? 'ffmpeg', [
      '-nostdin', '-v', 'error', '-y', '-protocol_whitelist', 'file,pipe', '-i', input, '-map', '0:a:0', ...args, output,
    ], {stdio: 'ignore', timeout: 600000});
  } catch {
    throw new Error('FFmpeg não conseguiu preparar a faixa de áudio');
  }
}
