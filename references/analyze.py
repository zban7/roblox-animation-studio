#!/usr/bin/env python3
"""Extract a reusable local inventory and frame/audio evidence with FFmpeg."""

import argparse
import csv
import hashlib
import json
import subprocess
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory

SCHEMA_VERSION = 1
METRIC_WIDTH = 64
METRIC_HEIGHT = 96
FRAME_BYTES = METRIC_WIDTH * METRIC_HEIGHT
# Adjacent-frame normalized gray difference. Candidates require visual review.
CUT_THRESHOLD = 0.15


def run(*args):
    return subprocess.run(args, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          text=True).stdout


def version(tool):
    return run(tool, '-version').splitlines()[0]


def dump(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def probe(source):
    data = json.loads(run('ffprobe', '-v', 'error', '-show_streams', '-show_format',
                          '-of', 'json', str(source)))
    data.get('format', {}).pop('filename', None)
    return data


def frame_rows(source, stream_index):
    info = json.loads(run('ffprobe', '-v', 'error', '-select_streams', str(stream_index), '-show_frames',
                          '-show_entries', 'frame=best_effort_timestamp,pts,pkt_dts,duration,pkt_duration,pict_type,key_frame',
                          '-of', 'json', str(source)))
    return info.get('frames', [])


def cadence(ticks, time_base):
    if len(ticks) < 2 or any(tick is None for tick in ticks):
        return {'mode': 'unknown', 'observed_fps_between_first_and_last_pts': None}
    deltas = [end - start for start, end in zip(ticks, ticks[1:])]
    span = ticks[-1] - ticks[0]
    if min(deltas) <= 0:
        return {'mode': 'nonmonotonic_or_repeated_pts', 'observed_fps_between_first_and_last_pts': None}
    # A rational fixed cadence can alternate between adjacent tick distances.
    uniform = all(abs((tick - ticks[0]) * (len(ticks) - 1) - i * span)
                  <= len(ticks) - 1 for i, tick in enumerate(ticks))
    rate = Fraction(len(ticks) - 1, span) / time_base
    return {'mode': 'cfr_consistent' if uniform else 'vfr_or_discontinuous',
            'observed_fps_between_first_and_last_pts': float(rate),
            'observed_fps_rational': str(rate),
            'delta_ticks_histogram': dict(sorted(Counter(deltas).items()))}


def frame_metrics(raw_file, rows, stream, output):
    ticks = [int(row['best_effort_timestamp']) if 'best_effort_timestamp' in row else None
             for row in rows]
    time_base = Fraction(stream['time_base'])
    first_tick = ticks[0]
    candidates = []
    fields = ['frame', 'presentation_tick', 'container_pts_tick', 'presentation_s',
              'video_relative_s', 'duration_s', 'picture_type', 'key_frame', 'mean_gray',
              'gray_difference', 'equal_gray_proxy', 'cut_candidate']
    with raw_file.open('rb') as raw, (output / 'frames.csv').open('w', newline='') as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fields, lineterminator='\n')
        writer.writeheader()
        previous = None
        for ordinal, (row, tick) in enumerate(zip(rows, ticks)):
            pixels = raw.read(FRAME_BYTES)
            if len(pixels) != FRAME_BYTES:
                raise ValueError(f'Decoded frame count is lower than ffprobe count ({ordinal}/{len(rows)})')
            distance = (sum(abs(a - b) for a, b in zip(previous, pixels))
                        / (FRAME_BYTES * 255) if previous is not None else None)
            candidate = distance is not None and distance >= CUT_THRESHOLD
            if candidate:
                candidates.append(ordinal)
            duration = row.get('duration', row.get('pkt_duration'))
            writer.writerow({
                'frame': ordinal, 'presentation_tick': tick, 'container_pts_tick': row.get('pts'),
                'presentation_s': float(tick * time_base) if tick is not None else None,
                'video_relative_s': float((tick - first_tick) * time_base)
                if tick is not None and first_tick is not None else None,
                'duration_s': float(int(duration) * time_base) if duration is not None else None,
                'picture_type': row.get('pict_type'), 'key_frame': row.get('key_frame'),
                'mean_gray': round(sum(pixels) / (FRAME_BYTES * 255), 6),
                'gray_difference': round(distance, 6) if distance is not None else None,
                'equal_gray_proxy': int(previous == pixels) if previous is not None else None,
                'cut_candidate': int(candidate),
            })
            previous = pixels
        if raw.read(1):
            raise ValueError('Decoded frame count exceeds ffprobe count')
    return {'decoded_frames': len(rows), **cadence(ticks, time_base),
            'video_time_base': str(time_base), 'first_presentation_tick': first_tick,
            'cut_candidates': candidates, 'cut_threshold': CUT_THRESHOLD,
            'gray_proxy_px': [METRIC_WIDTH, METRIC_HEIGHT]}


def extract_audio(source, audio_streams, output):
    manifest = []
    for stream in audio_streams:
        index = stream['index']
        wav = output / f'audio-stream-{index}.wav'
        run('ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-i', str(source),
            '-map', f'0:{index}', '-c:a', 'pcm_f32le', str(wav))
        analysis = subprocess.run(
            ['ffmpeg', '-nostdin', '-hide_banner', '-nostats', '-xerror', '-i', str(wav),
             '-af', 'silencedetect=n=-45dB:d=0.08,ebur128=peak=true:framelog=verbose',
             '-f', 'null', '-'], check=True, capture_output=True, text=True)
        (output / f'audio-stream-{index}.log').write_text(analysis.stderr, encoding='utf-8')
        manifest.append({'stream_index': index, 'original_stream_start_time_s': stream.get('start_time'),
                         'wav': wav.name, 'log': f'audio-stream-{index}.log'})
    return manifest


def analyze(source, cache, export_jpegs, video_stream_index):
    with source.open('rb') as original:
        sha = hashlib.file_digest(original, 'sha256').hexdigest()
    config = {'schema_version': SCHEMA_VERSION, 'sha256': sha, 'export_jpegs': export_jpegs,
              'requested_video_stream_index': video_stream_index,
              'ffmpeg': version('ffmpeg'), 'ffprobe': version('ffprobe')}
    key = hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()[:16]
    destination = cache / f'{sha}-{key}'
    if (destination / 'summary.json').is_file():
        return destination
    cache.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix='.extract-', dir=cache) as temporary:
        output = Path(temporary)
        data = probe(source)
        video = next((s for s in data['streams'] if s['codec_type'] == 'video'
                      and not s.get('disposition', {}).get('attached_pic')
                      and (video_stream_index is None or s['index'] == video_stream_index)), None)
        if video is None:
            raise ValueError('No matching non-cover video stream')
        rows = frame_rows(source, video['index'])
        if not rows:
            raise ValueError('No decodable frames in the selected video stream')
        raw_file = output / 'gray.raw'
        command = ['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-threads', '2', '-i', str(source),
                   '-map', f"0:{video['index']}", '-an', '-sn', '-dn',
                   '-vf', f'scale={METRIC_WIDTH}:{METRIC_HEIGHT},format=gray',
                   '-fps_mode', 'passthrough', '-threads', '1', '-f', 'rawvideo', str(raw_file)]
        if export_jpegs:
            (output / 'frames').mkdir()
            command.extend(['-map', f"0:{video['index']}", '-an', '-sn', '-dn',
                            '-vf', "scale='min(iw,1080)':'min(ih,1920)':force_original_aspect_ratio=decrease",
                            '-fps_mode', 'passthrough', '-threads', '2', '-q:v', '3',
                            '-start_number', '0', str(output / 'frames' / '%08d.jpg')])
        run(*command)
        if export_jpegs and sum(1 for _ in (output / 'frames').glob('*.jpg')) != len(rows):
            raise ValueError('JPEG count differs from ffprobe frame count')
        metrics = frame_metrics(raw_file, rows, video, output)
        raw_file.unlink()
        audio_streams = [s for s in data['streams'] if s['codec_type'] == 'audio']
        audio = extract_audio(source, audio_streams, output)
        dump(output / 'probe.json', data)
        dump(output / 'summary.json', {**config, **metrics, 'video_stream_index': video['index'],
                                      'audio_tracks': audio})
        try:
            output.rename(destination)
        except OSError:
            if not (destination / 'summary.json').is_file():
                raise
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--cache', type=Path, required=True, help='Private output directory')
    parser.add_argument('--jpegs', action='store_true', help='Save consecutive review images')
    parser.add_argument('--video-stream', type=int, help='Absolute stream index from ffprobe')
    args = parser.parse_args()
    try:
        print(analyze(args.source.resolve(strict=True), args.cache.resolve(), args.jpegs, args.video_stream))
    except subprocess.CalledProcessError as error:
        sys.exit(error.stderr or f'External tool exited with status {error.returncode}')
    except (OSError, ValueError) as error:
        sys.exit(str(error))


if __name__ == '__main__':
    main()
