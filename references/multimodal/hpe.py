"""Offline orchestration for the Hybrid Perception Engine."""
import time
from pathlib import Path
from tempfile import TemporaryDirectory

from . import media
from .core import digest, file_digest, number, private_path, read, save


# Bump when the evidence schema or measurements change so prior caches remain readable.
EVIDENCE_VERSION = 5


def window_spec(job, duration, source_hash):
    start, end = number(job["start_s"]), number(job["end_s"])
    if not 0 <= start < end <= duration:
        raise ValueError("Janela HPE fora da timeline.")
    return {"start_s": start, "end_s": end, "source_sha256": source_hash}


def compare_cuts(pairs, anchors, complete):
    """Compare review anchors at exact source PTS. Offsets from models need manual pairing."""
    expected = set(anchors)
    results = {}
    for label, field in (("baseline", "baseline_cut_candidate"), ("hpe", "cut_candidate")):
        predicted = {row["source_s"] for row in pairs if row[field]}
        missed = sorted(expected - predicted)
        excess = sorted(predicted - expected)
        matched = len(expected) - len(missed)
        results[label] = {
            "matched": matched, "missed_source_s": missed, "unmatched_candidate_source_s": excess,
            "mean_absolute_error_s": 0.0 if matched else None,
            "recall": matched / len(expected) if expected else None,
            "precision": matched / len(predicted) if predicted and complete else None,
            "false_positives": len(excess) if complete else None,
        }
    return {"status": "complete_anchor_set" if complete else "partial_anchor_set", "results": results}


def nearby_onsets(events, onsets, tolerance=0.25):
    result = []
    for event in events:
        stamp = event["source_s"]
        closest = min(onsets, key=lambda onset: abs(onset - stamp), default=None)
        if closest is not None and abs(closest - stamp) <= tolerance:
            result.append({"event_frame": event["frame"], "event_kind": event["kind"],
                           "visual_source_s": stamp, "onset_source_s": closest,
                           "offset_s": round(closest - stamp, 6), "status": "requires_listening"})
    return result


def measure_visual(source, spec, meta, flow):
    from .tracking import follow_region
    from .vision import composition, detail_windows, motion_pairs

    started = time.perf_counter()
    timeline, frames = media.visual_frames(source, spec, meta, preserve_aspect=False)
    decoded_s = time.perf_counter() - started
    pairs, events = composition(frames, timeline)
    composition_s = time.perf_counter() - started - decoded_s
    motion_pairs(frames, timeline, pairs, flow)
    windows = detail_windows(pairs, spec["start_s"], spec["end_s"])
    cuts = {entry["frame"] for entry in events if entry["kind"] == "cut"}
    tracks = [follow_region(frames, timeline, cuts, region) for region in spec.get("regions", [])]
    anchors = spec.get("cut_anchors_source_s")
    if anchors is not None and not set(anchors).issubset({stamp for _, stamp in timeline}):
        raise ValueError("Âncoras HPE devem corresponder aos PTS do recorte.")
    return {
        "proxy_size": [frames.shape[2], frames.shape[1]],
        "flow": flow, "events": events, "pairs": pairs, "review_windows": windows, "tracks": tracks,
        "cut_comparison": compare_cuts(pairs, anchors, spec["cut_anchors_complete"]) if anchors is not None else None,
        "source_frames": [{"frame": ordinal, "source_s": pts} for ordinal, pts in timeline],
        "coverage": {
            "decoded_frames": len(frames), "computed_frames": len(frames),
            "motion_pairs": sum(row["motion"] is not None for row in pairs),
            "model_input_frames": 0, "semantic_frames_reviewed": 0,
            "semantic_unreviewed": [[spec["start_s"], spec["end_s"]]],
        },
        "timing_s": {
            "decode": decoded_s, "composition": composition_s,
            "visual_total": time.perf_counter() - started,
        },
        "limitations": [
            "Cortes, flashes e fades são candidatos a revisão por quadros.",
            "O proxy redimensiona a fonte para o tamanho informado. A velocidade usa pixels do proxy por segundo.",
            "O movimento global é uma transformação aparente. O residual pode conter paralaxe, objetos ou erro.",
            "A identidade das regiões é fornecida pelo revisor. Perdas podem decorrer de oclusão, corte ou erro.",
        ],
    }


def measure_audio(source, spec, meta, cache, whisper):
    from .audio import measure

    started = time.perf_counter()
    with TemporaryDirectory(dir=cache) as temporary:
        wav = media.extract(source, Path(temporary), spec, meta, "audio")
        metrics = measure(wav, spec["start_s"], whisper)
    metrics["timing_s"] = time.perf_counter() - started
    return metrics


def run(manifest_path, cache_path, flow, max_jobs, audio=False, whisper_model=None):
    from .tracking import region_specs

    manifest = private_path(manifest_path)
    cache = private_path(cache_path)
    document = read(manifest)
    jobs = document["jobs"]
    if not isinstance(jobs, list) or not 0 < len(jobs) <= max_jobs:
        raise ValueError("O manifesto HPE deve conter um lote delimitado de trabalhos.")
    tools = media.versions()
    if whisper_model and not audio:
        raise ValueError("--whisper-model exige --audio no HPE.")
    whisper = private_path(whisper_model) if whisper_model else None
    if whisper is not None and not (whisper / "model.bin").is_file():
        raise ValueError("Modelo HPE de transcrição deve ser um CTranslate2 já disponível localmente.")
    weights = {file.name: file_digest(file) for file in whisper.iterdir() if file.is_file()} if whisper else None
    package_names = ("opencv-python-headless", "numpy", "librosa", "faster-whisper", "ctranslate2")
    packages = media.package_versions(package_names)
    cache.mkdir(parents=True, exist_ok=True)
    hashes = {}
    for index, job in enumerate(jobs):
        supplied = Path(job["source"])
        source = private_path(supplied if supplied.is_absolute() else manifest.parent / supplied)
        if source not in hashes:
            hashes[source] = file_digest(source)
        sha = hashes[source]
        if job["source_sha256"] != sha:
            raise ValueError("SHA-256 HPE diverge da versão autorizada.")
        meta = media.timeline(source, cache, sha, tools)
        spec = window_spec(job, meta["duration_s"], sha)
        spec["regions"] = region_specs(job.get("regions", []), spec["start_s"], spec["end_s"])
        if "cut_anchors_source_s" in job:
            anchor_input = job["cut_anchors_source_s"]
            complete = job.get("cut_anchors_complete", False)
            if not isinstance(anchor_input, list) or type(complete) is not bool:
                raise ValueError("Informe âncoras de corte em uma lista e cobertura completa como booleano.")
            anchors = [round(number(stamp), 6) for stamp in anchor_input]
            if len(anchors) != len(set(anchors)):
                raise ValueError("Âncoras de corte HPE duplicadas.")
            spec.update(cut_anchors_source_s=sorted(anchors), cut_anchors_complete=complete)
        key = digest([EVIDENCE_VERSION, spec, tools, packages, flow, audio, weights])
        output = cache / f"hpe-{key}.json"
        cached = output.exists()
        if not cached:
            visual = measure_visual(source, spec, meta, flow)
            sound = measure_audio(source, spec, meta, cache, whisper) if audio else None
            alignment = nearby_onsets(visual["events"], sound["onsets_source_s"]) if sound else []
            save(output, {"schema_version": EVIDENCE_VERSION, "phase": "visual",
                          **spec, "tools": tools, "packages": packages, "visual": visual,
                          "audio": sound, "alignment_candidates": alignment, "whisper_model_hashes": weights})
        yield {"job": index, "status": "cached" if cached else "complete",
               "evidence": output.name, "window_s": [spec["start_s"], spec["end_s"]]}
