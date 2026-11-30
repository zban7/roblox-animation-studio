"""Build a private, restartable review kit from a completed offline HPE pass."""
import argparse
import json
from bisect import bisect_left
from fractions import Fraction
from itertools import groupby
from math import ceil
from pathlib import Path
from tempfile import TemporaryDirectory

from . import media
from .core import file_digest, private_path, read, save


def review_plan(visual, start, end, historical, dense_per_context=3):
    frames = visual["source_frames"]
    stamps = [row["source_s"] for row in frames]
    ordinals = [row["frame"] for row in frames]
    if not frames or stamps[0] < start or stamps[-1] >= end:
        raise ValueError("Os quadros não correspondem à janela HPE.")
    cuts = [event for event in visual["events"] if event["kind"] == "cut"]
    boundaries = [start, *(event["source_s"] for event in cuts), end]
    if any(a >= b for a, b in zip(boundaries, boundaries[1:])):
        raise ValueError("As fronteiras HPE devem estar em ordem estrita.")

    duration = end - start
    count = ceil(duration / 30)
    length = min(duration, max(20, duration / count))
    step = (duration - length) / max(1, count - 1)
    contexts = [[round(start + i * step, 6), end if i == count - 1 else round(start + i * step + length, 6)]
                for i in range(count)]
    context_indices = {min(bisect_left(stamps, start + i / 2), len(stamps) - 1)
                       for i in range(ceil((end - start) * 2))}
    context_indices.add(len(stamps) - 1)
    stills = set(context_indices)
    scenes = []
    for index, (left, right) in enumerate(zip(boundaries, boundaries[1:]), 1):
        first, stop = bisect_left(stamps, left), bisect_left(stamps, right)
        mid = min(bisect_left(stamps, (left + right) / 2), stop - 1)
        neighbors = range(max(0, first - 2), min(len(frames), first + 2))
        stills.update((*neighbors, mid, stop - 1))
        scenes.append({"id": f"S{index:03}", "window_s": [left, right],
                       "first_frame": ordinals[first], "last_frame": ordinals[stop - 1],
                       "representative_frame": ordinals[mid],
                       "boundary_frames": [ordinals[i] for i in neighbors],
                       "status": "candidate_scene"})

    dense = []
    for left, right in historical:
        if not start <= left < right <= end:
            raise ValueError("A âncora histórica está fora da faixa autorizada.")
        dense.append((left, right, "historical_anchor"))
    for left, right in contexts:
        candidates = [row for row in visual["pairs"] if left <= row["source_s"] < right
                      and row["motion"] and row["motion"]["residual_p90_px_s"] is not None]
        candidates.sort(key=lambda row: row["motion"]["residual_p90_px_s"], reverse=True)
        selected = 0
        for row in candidates:
            center = row["source_s"]
            if selected == dense_per_context:
                break
            if any(a - 0.6 <= center < b + 0.6 for a, b, _ in dense):
                continue
            dense.append((max(start, center - 0.6), min(end, center + 0.6), "residual_motion"))
            selected += 1

    windows = []
    for left, right, reason in sorted(dense):
        left, right = round(left, 6), round(right, 6)
        first, stop = bisect_left(stamps, left), bisect_left(stamps, right)
        stills.update(range(first, stop))
        windows.append({"window_s": [left, right], "reason": reason,
                        "frames": ordinals[first:stop]})
    return {"window_s": [start, end], "context_windows": contexts, "scenes": scenes,
            "hpe_review_windows": visual["review_windows"], "consecutive_windows": windows,
            "ocr_frames": sorted({*(ordinals[i] for i in context_indices),
                                  *(row["representative_frame"] for row in scenes)}),
            "native_frames": [frames[i] for i in sorted(stills)],
            "published_semantic_coverage": None}


def source_media(source, output):
    raw = media.call("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", source).stdout
    probe = json.loads(raw)
    audio = next((stream for stream in probe["streams"] if stream["codec_type"] == "audio"), None)
    audit = {"source_stream": audio, "decoded_mix": None}
    if audio is not None:
        wav = output / "full-mix.wav"
        if not wav.is_file():
            with TemporaryDirectory(dir=output) as tmp:
                temporary = Path(tmp) / wav.name
                media.call("ffmpeg", "-nostdin", "-v", "error", "-n", "-i", source, "-map", f"0:{audio['index']}",
                           "-map_metadata", "-1", "-map_chapters", "-1", "-vn", "-c:a", "pcm_s24le", temporary)
                temporary.rename(wav)
        raw = media.call("ffprobe", "-v", "error", "-show_streams", "-select_streams", "a:0", "-of", "json", wav).stdout
        mix = json.loads(raw)["streams"][0]
        if any(audio[key] != mix[key] for key in ("channels", "sample_rate")):
            raise ValueError("O mix decodificado diverge da configuração da faixa de origem.")
        duration = Fraction(mix["duration_ts"]) * Fraction(mix["time_base"])
        audit["decoded_mix"] = {"samples_per_channel": int(duration * int(mix["sample_rate"])),
                                "duration_s": float(duration), "channels": mix["channels"],
                                "sample_rate": int(mix["sample_rate"]), "sha256": file_digest(wav)}
    return audit


def export_frames(source, rows, output):
    output.mkdir(exist_ok=True)
    missing = [row["frame"] for row in rows if not (output / f"{row['frame']:06}.jpg").is_file()]
    if not missing:
        return
    terms = []
    for _, group in groupby(enumerate(missing), key=lambda row: row[1] - row[0]):
        first, *rest = (ordinal for _, ordinal in group)
        terms.append(f"between(n\\,{first}\\,{rest[-1]})" if rest else f"eq(n\\,{first})")
    while len(terms) > 1:
        terms = [f"({'+'.join(terms[start:start + 2])})" for start in range(0, len(terms), 2)]
    with TemporaryDirectory(dir=output) as tmp:
        temporary = Path(tmp)
        expression = temporary / "select.txt"
        expression.write_text(f"select={terms[0]}", encoding="ascii")
        media.call("ffmpeg", "-nostdin", "-v", "error", "-n", "-i", source, "-map", "0:V:0",
                   "-/filter:v", expression, "-fps_mode", "passthrough", "-q:v", 2,
                   "-threads:v", 1, "-start_number", 0, temporary / "%06d.jpg")
        images = sorted(temporary.glob("*.jpg"))
        if len(images) != len(missing):
            raise ValueError("O conjunto de quadros nativos não corresponde aos ordinais solicitados.")
        for image, ordinal in zip(images, missing, strict=True):
            image.rename(output / f"{ordinal:06}.jpg")


def run(manifest_path, hpe_path, output_path, historical):
    manifest = private_path(manifest_path)
    evidence = private_path(hpe_path)
    output = private_path(output_path)
    jobs = read(manifest)["jobs"]
    if len(jobs) != 1:
        raise ValueError("O kit de revisão exige um trabalho por manifesto.")
    job = jobs[0]
    source = private_path(manifest.parent / job["source"])
    hpe = read(evidence)
    if (file_digest(source), job["start_s"], job["end_s"]) != (
        job["source_sha256"], hpe["start_s"], hpe["end_s"]
    ) or hpe["source_sha256"] != job["source_sha256"]:
        raise ValueError("Versão ou janela do material diverge do manifesto HPE.")
    output.mkdir(parents=True, exist_ok=True)
    identity = output / "study-source.json"
    version = {"source_sha256": job["source_sha256"], "window_s": [job["start_s"], job["end_s"]]}
    if identity.is_file():
        if read(identity) != version:
            raise ValueError("O diretório de revisão pertence a outra referência ou janela.")
    else:
        if any(output.iterdir()):
            raise ValueError("O diretório de revisão sem identificação deve estar vazio.")
        save(identity, version)
    plan = review_plan(hpe["visual"], hpe["start_s"], hpe["end_s"], historical)
    plan["source_sha256"] = job["source_sha256"]
    plan["hpe_evidence"] = evidence.name
    audio = source_media(source, output)
    audio["hpe_window_duration_s"] = hpe["audio"]["duration_s"] if hpe["audio"] else None
    save(output / "audio-audit.json", audio)
    export_frames(source, plan["native_frames"], output / "frames")
    save(output / "review-plan.json", plan)
    return plan


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest")
    parser.add_argument("hpe_evidence")
    parser.add_argument("output")
    parser.add_argument("--historical", type=float, nargs=2, action="append", default=[], metavar=("START", "END"))
    args = parser.parse_args()
    plan = run(args.manifest, args.hpe_evidence, args.output, args.historical)
    print(f"{len(plan['scenes'])} candidate scenes; {len(plan['native_frames'])} native frames")


if __name__ == "__main__":
    main()
