import {execFileSync, spawnSync} from 'node:child_process';
import {z} from 'zod';
import {renderProfiles} from '../src/render-profiles.ts';

const probeSchema = z.object({
  streams: z.array(z.looseObject({codec_type: z.string()})),
  format: z.object({duration: z.coerce.number().positive()}),
});

function checkMedia() {
  const [, , input, composition, range] = process.argv;
  const profile = renderProfiles.find(profile => profile.id === composition);
  if (!input || !profile) {
    throw new Error('Uso — npm run media:check -- arquivo.mp4 LobbyProof|LobbyPreview|LobbyFinal [inicio-fim]');
  }

  let frames: number = profile.durationInFrames;
  if (range !== undefined) {
    const match = /^(\d+)-(\d+)$/.exec(range);
    if (!match) throw new Error('Informe um intervalo inclusivo na forma inicio-fim');
    const first = Number(match[1]);
    const last = Number(match[2]);
    if (first > last || last >= frames) throw new Error('Intervalo fora da composição');
    frames = last - first + 1;
  }

  const ffprobe = process.env.FFPROBE ?? 'ffprobe';
  const ffmpeg = process.env.FFMPEG ?? 'ffmpeg';
  const probe = probeSchema.parse(JSON.parse(execFileSync(ffprobe, [
    '-v', 'error', '-count_frames', '-show_streams', '-show_format', '-of', 'json', '-i', input,
  ], {encoding: 'utf8'})));
  const video = probe.streams.find(stream => stream.codec_type === 'video');
  const audio = probe.streams.find(stream => stream.codec_type === 'audio');
  if (video?.width !== profile.width || video.height !== profile.height ||
      Number(video.nb_read_frames) !== frames || video.avg_frame_rate !== `${profile.fps}/1` ||
      Math.abs(probe.format.duration - frames / profile.fps) > 1 / profile.fps) {
    throw new Error(`Resolução, FPS, quadros ou duração incompatíveis com ${profile.id} (${frames} quadros)`);
  }
  if (!audio) throw new Error('A faixa de áudio está ausente');

  const decoded = spawnSync(ffmpeg, [
    '-hide_banner', '-nostdin', '-nostats', '-xerror', '-i', input, '-map', '0:v:0', '-map', '0:a:0',
    '-af', 'volumedetect', '-f', 'null', '-',
  ], {stdio: ['ignore', 'ignore', 'pipe'], encoding: 'utf8'});
  if (decoded.error) throw decoded.error;
  if (decoded.status !== 0) throw new Error(decoded.stderr || 'FFmpeg falhou na decodificação');
  const peak = /max_volume: ([-\d.]+) dB/.exec(decoded.stderr)?.[1];
  console.log(JSON.stringify({
    composition, frames, fps: profile.fps, width: profile.width, height: profile.height, duration: probe.format.duration,
    video: {codec: video.codec_name, colorSpace: video.color_space, pixelFormat: video.pix_fmt},
    audio: {codec: audio.codec_name, channels: audio.channels, sampleRate: audio.sample_rate, peakDbfs: peak === undefined ? null : Number(peak)},
  }, null, 2));
}

try {
  checkMedia();
} catch (error) {
  console.error(error instanceof Error ? error.message : String(error));
  process.exitCode = 1;
}
