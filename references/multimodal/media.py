"""Source PTS, controlled media derivatives and local measurements."""
import importlib.metadata
import json
import math
import os
import subprocess
from pathlib import Path

from .core import digest, read, save

TIMEOUT = 120
WIDTH, HEIGHT = 160, 288


def call(binary, *args, timeout=TIMEOUT):
    try:
        return subprocess.run(
            [os.environ.get(binary.upper(), binary), *map(str, args)],
            check=True, capture_output=True, timeout=timeout,
        )
    except (OSError, subprocess.SubprocessError) as error:
        raise ValueError(f"{binary} indisponível ou falhou ({type(error).__name__}).") from None


def versions():
    return {tool: call(tool, "-version").stdout.splitlines()[0].decode("utf-8", "replace")
            for tool in ("ffmpeg", "ffprobe")}


def read_mono_pcm(source, sample_rate, *, sample_format="f32le"):
    """Decode local audio on the sample grid required by its analysis."""
    return call("ffmpeg", "-nostdin", "-v", "error", "-i", source, "-ac", 1,
                "-ar", sample_rate, "-f", sample_format, "-").stdout


def timeline(source, cache, source_sha, tool_versions):
    path = cache / ("timeline-" + digest([source_sha, tool_versions]) + ".json")
    if path.exists():
        return read(path)
    meta = json.loads(call("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", source).stdout)
    video = next((row for row in meta["streams"] if row["codec_type"] == "video"
                  and not row.get("disposition", {}).get("attached_pic")), None)
    audio = next((row for row in meta["streams"] if row["codec_type"] == "audio"), None)
    if video is None:
        raise ValueError("Stream de vídeo ausente.")
    raw = json.loads(call("ffprobe", "-v", "error", "-select_streams", video["index"], "-show_frames",
                          "-show_entries", "frame=best_effort_timestamp_time,duration_time,pkt_duration_time",
                          "-of", "json", source).stdout)["frames"]
    absolute = [float(frame["best_effort_timestamp_time"]) for frame in raw]
    if not absolute or any(not math.isfinite(pts) for pts in absolute) or any(
        b <= a for a, b in zip(absolute, absolute[1:])
    ):
        raise ValueError("PTS ausentes ou sem ordem estritamente crescente.")
    origin = absolute[0]
    timestamps = [round(pts - origin, 6) for pts in absolute]
    tail = raw[-1].get("duration_time") or raw[-1].get("pkt_duration_time")
    if tail and tail != "N/A" and float(tail) > 0:
        duration = timestamps[-1] + float(tail)
        duration_basis = "last_frame_end"
    else:
        duration = float(meta["format"]["duration"]) + float(meta["format"].get("start_time", 0)) - origin
        duration_basis = "container_end"
    result = dict(origin_pts_s=origin, duration_s=round(duration, 6), duration_basis=duration_basis,
                  pts=timestamps, video_stream=video["index"], audio_stream=audio["index"] if audio else None,
                  audio_start_pts_s=audio.get("start_time") if audio else None,
                  width=video["width"], height=video["height"], nominal_fps=video["avg_frame_rate"])
    if result["duration_s"] <= timestamps[-1]:
        raise ValueError("Fim da mídia indeterminado.")
    save(path, result)
    return result


def bounds(spec, meta):
    return meta["origin_pts_s"] + spec["start_s"], meta["origin_pts_s"] + spec["end_s"]


def video_filter(spec, meta):
    start, end = bounds(spec, meta)
    return f"trim=start={start:.6f}:end={end:.6f},setpts=PTS-({start:.6f})/TB"


def audio_filter(spec, meta):
    if meta["audio_stream"] is None:
        raise ValueError("A fonte não contém faixa sonora.")
    start, end = bounds(spec, meta)
    return f"atrim=start={start:.6f}:end={end:.6f},asetpts=PTS-({start:.6f})/TB,aresample=async=1:first_pts=0"


def extract(source, directory, spec, meta, modality, timeout=TIMEOUT):
    directory.mkdir(parents=True, exist_ok=True)
    common = ("-nostdin", "-v", "error", "-y", "-copyts", "-i", source)
    if modality == "audio":
        path = directory / "window.wav"
        call("ffmpeg", *common, "-map", f"0:{meta['audio_stream']}", "-af", audio_filter(spec, meta), "-vn",
             "-map_metadata", "-1", "-map_chapters", "-1", "-c:a", "pcm_s16le", "-ar", 48000, path, timeout=timeout)
    else:
        path = directory / "window.mp4"
        audio = ()
        if spec["phase"] == "global" and meta["audio_stream"] is not None:
            audio = ("-map", f"0:{meta['audio_stream']}", "-af", audio_filter(spec, meta), "-c:a", "aac")
        encoding = ("-preset", "slow", "-crf", "20") if spec.get("transport") == "inline" else ("-crf", "17")
        call("ffmpeg", *common, "-map", f"0:{meta['video_stream']}", "-vf", video_filter(spec, meta),
             "-fps_mode", "passthrough", "-c:v", "libx264", *encoding, "-pix_fmt", "yuv420p",
             *audio, "-map_metadata", "-1", "-map_chapters", "-1", "-movflags", "+faststart", path, timeout=timeout)
    if path.stat().st_size < 100:
        raise ValueError("Extrato vazio.")
    return path


def visual_frames(source, spec, meta, width=WIDTH, height=HEIGHT, preserve_aspect=True):
    import numpy as np

    pts = [(index, value) for index, value in enumerate(meta["pts"]) if spec["start_s"] <= value < spec["end_s"]]
    video = f"{video_filter(spec, meta)},scale={width}:{height}"
    if preserve_aspect:
        video += f":force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2"
    pixels = call("ffmpeg", "-nostdin", "-v", "error", "-copyts", "-i", source,
                  "-map", f"0:{meta['video_stream']}", "-vf", video + ",format=gray", "-fps_mode", "passthrough",
                  "-f", "rawvideo", "-threads:v", 1, "-").stdout
    if len(pixels) != width * height * len(pts) or not pts:
        raise ValueError("A contagem de quadros decodificados diverge do ffprobe.")
    return pts, np.frombuffer(pixels, dtype=np.uint8).reshape(-1, height, width)


def motion(source, spec, meta):
    import cv2
    import numpy as np

    pts, frames = visual_frames(source, spec, meta)
    result = []
    for index, ((ordinal, stamp), current) in enumerate(zip(pts, frames)):
        entry = dict(frame=ordinal, source_s=stamp)
        if index:
            previous = frames[index - 1]
            change = float(cv2.absdiff(previous, current).mean() / 255)
            entry.update(change=change, cut_candidate=change >= 0.15)
            if change < 0.15:
                flow = cv2.calcOpticalFlowFarneback(previous, current, None, 0.5, 3, 15, 3, 5, 1.2, 0)
                magnitudes = np.linalg.norm(flow, axis=-1)
                entry.update(flow_median_px=float(np.median(magnitudes)),
                             flow_p90_px=float(np.percentile(magnitudes, 90)))
        result.append(entry)
    return {"proxy_size": [WIDTH, HEIGHT], "frames": result,
            "limitations": ["Fluxo mede deslocamento no proxy, combinando câmera, sujeitos e efeitos."]}


def mix_diagnostics(wav):
    settings = ("-nostdin", "-hide_banner", "-nostats", "-i", wav, "-af",
                "ebur128=peak=true,silencedetect=noise=-45dB:d=0.08", "-f", "null", "-")
    return call("ffmpeg", *settings).stderr.decode("utf-8", "replace")


def word_evidence(audio, start, whisper_model, device="cpu"):
    from faster_whisper import WhisperModel

    folder = Path(whisper_model)
    if not (folder / "model.bin").is_file():
        raise ValueError("Indique um diretório local de modelo CTranslate2.")
    model = WhisperModel(str(folder), device=device, compute_type="float16" if device == "cuda" else "int8",
                         local_files_only=True)
    segments, info = model.transcribe(audio, word_timestamps=True, beam_size=5)
    words = [{"word": word.word, "start_source_s": start + word.start,
              "end_source_s": start + word.end, "probability": word.probability}
             for segment in segments for word in (segment.words or [])
             if word.start is not None and word.end is not None]
    return {"language": info.language, "words": words}


def sound(wav, start, whisper_model=None, device="cpu"):
    import librosa
    import numpy as np

    audio, sample_rate = librosa.load(wav, sr=16000, mono=True)
    if len(audio) < 1024:
        raise ValueError("Áudio insuficiente para análise espectral.")
    hop = 160
    rms = librosa.feature.rms(y=audio, frame_length=1024, hop_length=hop)[0]
    onsets = librosa.onset.onset_detect(y=audio, sr=sample_rate, hop_length=hop, units="time")
    pitches, voiced, _ = librosa.pyin(audio, fmin=70, fmax=500, sr=sample_rate, hop_length=hop)
    result = {
        "time_origin_source_s": start,
        "rms": [{"source_s": start + index * hop / sample_rate, "dbfs": float(20 * np.log10(max(value, 1e-8)))}
                for index, value in enumerate(rms)],
        "onsets_source_s": [float(value) + start for value in onsets],
        "mix_pitch_candidates": [{"source_s": start + index * hop / sample_rate, "hz": float(value)}
                                 for index, value in enumerate(pitches) if voiced[index] and np.isfinite(value)],
        "ffmpeg_log": mix_diagnostics(wav),
        "words": None,
        "limitations": ["pYIN opera sobre o mix mono e pode estimar música ou harmônicos, sem isolar a voz.",
                        "O log FFmpeg usa segundos relativos ao WAV."],
    }
    if whisper_model:
        result.update(word_evidence(audio, start, whisper_model, device))
    return result


def package_versions(names):
    found = {}
    for name in names:
        try:
            found[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            found[name] = None
    return found
