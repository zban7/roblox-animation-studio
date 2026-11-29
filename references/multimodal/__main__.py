"""CLI for audiovisual analysis. Run from the repository root."""
import argparse
import json
import sys
import time
from pathlib import Path
from tempfile import TemporaryDirectory

from . import gemini, hpe, media, probe, queue
from .core import (
    FREE_MODELS, MODEL, authorize, build_spec, checkpoint, circuit_result, digest, estimate, file_digest,
    finish, number, paid_equivalent, private_path, read, reserve, save,
)
from .review import consolidate


def emit(value):
    print(json.dumps(value, ensure_ascii=True))


def limits(policy):
    for name in ("rpm", "tpm", "rpd", "max_input_tokens", "max_seconds"):
        if type(policy.get(name)) is not int or policy[name] <= 0:
            raise ValueError(f"Teto positivo obrigatório: {name}.")
    if not isinstance(policy.get("project_scope"), str) or not policy["project_scope"].strip():
        raise ValueError("Identificador do projeto inválido.")


def local_metrics(source, cache, spec, meta, tools, args):
    phase = spec["phase"]
    if phase == "global":
        return None
    local = {"source_sha256": spec["source_sha256"], "phase": phase,
             "start_s": spec["start_s"], "end_s": spec["end_s"]}
    packages = media.package_versions(("opencv-python-headless", "numpy", "librosa", "faster-whisper", "ctranslate2"))
    model_hashes = None
    if phase == "audio" and args.whisper_model:
        model = private_path(args.whisper_model)
        model_hashes = {file.name: file_digest(file) for file in model.iterdir() if file.is_file()}
    key = digest([spec["version"], local, tools, packages, model_hashes, args.device])
    path = cache / f"local-{key}.json"
    if not path.exists():
        if phase == "visual":
            metrics = media.motion(source, spec, meta)
        else:
            if args.whisper_model and args.device == "cuda":
                if not all(value is True for value in gemini.cuda_status().values()) and sys.platform == "win32":
                    raise ValueError("CUDA 12/cuBLAS/cuDNN 9 indisponíveis no Windows.")
                import ctranslate2

                if not ctranslate2.get_cuda_device_count() or "float16" not in ctranslate2.get_supported_compute_types("cuda"):
                    raise ValueError("CTranslate2 não confirmou suporte CUDA float16.")
            with TemporaryDirectory(dir=cache) as temporary:
                wav = media.extract(source, Path(temporary), spec, meta, "audio")
                metrics = media.sound(wav, spec["start_s"], args.whisper_model, args.device)
        save(path, {**local, "tools": tools, "packages": packages, "metrics": metrics})
    return path


def adaptive_fps(path):
    entries = read(path)["metrics"]["frames"]
    if any(item.get("cut_candidate") for item in entries):
        return 24
    motion = max((item.get("flow_p90_px", 0) for item in entries), default=0)
    if motion >= 4:
        return 24
    return 12 if motion >= 1 else 8


def remote(source, cache, spec, meta, tools, policy, args, deadline):
    key = digest([spec, tools, media.package_versions(("google-genai",))])
    authorize(policy, spec, args.validate_model)
    key = queue.register(cache, key, spec, source, policy["project_scope"])
    result_path = cache / f"gemini-{key}.json"
    state, envelope = checkpoint(cache, key)
    if state == "complete":
        if not result_path.exists():
            save(result_path, envelope)
        return {"status": "cached", "result": result_path.name}
    if state != "received":
        if state == "submitted":
            raise ValueError("Checkpoint submetido com resultado incerto. Reconcilie antes de reenviar.")
        if state in {"rejected", "reconciled_unprocessed"} and not args.retry_rejected:
            raise ValueError("Checkpoint retido. Revise a tentativa antes de usar --retry-rejected.")
        tokens = estimate(spec)
        if tokens > policy["max_input_tokens"]:
            raise ValueError("Estimativa excede o teto de entrada autorizado.")
        left = deadline - time.time()
        if left < 1:
            raise ValueError("Tempo limite da execução atingido.")
        with TemporaryDirectory(dir=cache) as temp:
            upload = media.extract(source, Path(temp), spec, meta, spec["phase"], timeout=min(left, media.TIMEOUT))
            if not reserve(cache, key, policy, tokens, deadline, args.retry_rejected, spec["model"]):
                return {"status": "cached", "result": result_path.name}
            try:
                envelope = gemini.run(
                    upload, spec, deadline,
                    lambda state, data, usage: finish(cache, key, state, data, usage),
                )
            except gemini.ProviderError as error:
                rejected = not error.generation_started or error.code in (400, 401, 403, 404, 429)
                finish(cache, key, "rejected" if rejected else "submitted",
                       {"error": str(error), "http": error.code, "latency_s": error.elapsed})
                circuit_result(cache, policy["project_scope"], spec["model"], key, error.transient)
                raise
            circuit_result(cache, policy["project_scope"], spec["model"], key, False)
    try:
        result = gemini.decode(envelope, spec["end_s"] - spec["start_s"])
    except ValueError as error:
        return {"status": "received_invalid", "endpoint": envelope.get("endpoint", "interactions"),
                "http": envelope.get("http"), "usage": envelope["usage"], "latency_s": envelope["latency_s"],
                "finish_reason": envelope.get("finish_reason"), "validation_error": type(error).__name__}
    record = {key: value for key, value in envelope.items() if key != "output_text"}
    record["analysis"] = result
    finish(cache, key, "complete", record)
    save(result_path, record)
    return {"status": "complete", "result": result_path.name, "usage": record["usage"],
            "endpoint": record.get("endpoint", "interactions"), "http": record.get("http"),
            "finish_reason": record.get("finish_reason"),
            "remote_cleanup": record.get("remote_cleanup"), "latency_s": record["latency_s"],
            "estimated_paid_equivalent_usd": record["estimated_paid_equivalent_usd"]}


def run(args):
    manifest = private_path(args.manifest)
    cache = private_path(args.cache)
    document = read(manifest)
    jobs = document["jobs"]
    if not isinstance(jobs, list) or len(jobs) > args.max_jobs:
        raise ValueError("O lote excede o número autorizado de trabalhos.")
    policy = document.get("policy", {})
    if args.send:
        limits(policy)
    if args.validate_model and (not args.send or any("model_candidates" in job for job in jobs)):
        raise ValueError("--validate-model exige envio com modelo explícito e sem seleção alternativa.")
    tools = media.versions()
    cache.mkdir(parents=True, exist_ok=True)
    deadline = time.time() + args.max_runtime
    failures = 0
    hashes = {}
    for index, job in enumerate(jobs):
        try:
            if time.time() >= deadline:
                raise ValueError("Tempo limite da execução atingido.")
            candidate = Path(job["source"])
            source = private_path(candidate if candidate.is_absolute() else manifest.parent / candidate)
            if source not in hashes:
                hashes[source] = file_digest(source)
            source_hash = hashes[source]
            meta = media.timeline(source, cache, source_hash, tools)
            adaptive = job.get("fps") == "adaptive"
            options = {key: value for key, value in job.items() if not (adaptive and key == "fps")}
            if adaptive and (job["phase"] != "visual" or job.get("mode", "static") != "static"):
                raise ValueError("FPS adaptativo exige passagem visual estática.")
            spec = build_spec(options, source_hash, meta["duration_s"])
            if args.send and "model_candidates" in job:
                for model in job["model_candidates"]:
                    candidate = {**spec, "model": model}
                    try:
                        authorize(policy, candidate)
                    except ValueError:
                        continue
                    spec = candidate
                    options["model"] = model
                    break
                else:
                    raise ValueError("Nenhum modelo candidato gratuito com capacidade, qualidade e autorização suficientes.")
            evidence = local_metrics(source, cache, spec, meta, tools, args) if args.local or adaptive else None
            if adaptive:
                spec = build_spec({**options, "fps": adaptive_fps(evidence)}, source_hash, meta["duration_s"])
            incoming = estimate(spec)
            row = {"job": index, "phase": spec["phase"], "mode": spec["mode"], "fps": spec["fps"],
                   "window_s": [spec["start_s"], spec["end_s"]], "sha256": source_hash,
                   "source_timeline": {key: val for key, val in meta.items() if key != "pts"},
                   "local_evidence": evidence.name if evidence else None,
                   "estimated_input_tokens": incoming,
                   "estimated_paid_equivalent_usd": paid_equivalent(spec["model"], incoming, spec["max_output_tokens"])}
            if args.send:
                row["remote"] = remote(source, cache, spec, meta, tools, policy, args, deadline)
                failures += row["remote"]["status"] == "received_invalid"
            emit(row)
        except (ValueError, OSError, ImportError, KeyError, TypeError) as error:
            failures += 1
            emit({"job": index, "error": str(error) if isinstance(error, (ValueError, ImportError)) else type(error).__name__})
            if getattr(error, "code", None) == 429:
                break
    return 1 if failures else 0


def doctor(args):
    packages = media.package_versions(("google-genai", "numpy", "opencv-python-headless", "librosa",
                                       "faster-whisper", "ctranslate2"))
    result = {"packages": packages, "cuda": gemini.cuda_status()}
    try:
        result["media_tools"] = media.versions()
    except ValueError as error:
        result["media_tools"] = str(error)
    if args.online:
        result["gemini"] = gemini.discovery(args.model)
    emit(result)
    return 0


def positive(value):
    value = int(value)
    if value <= 0:
        raise argparse.ArgumentTypeError("use um valor positivo")
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    test = sub.add_parser("doctor", help="Dependências e descoberta opcional sem mídia")
    test.add_argument("--online", action="store_true")
    test.add_argument("--model", default=MODEL)
    batch = sub.add_parser("run", aliases=["resume"], help="Planejar ou executar um lote sequencial")
    batch.add_argument("manifest")
    batch.add_argument("--cache", required=True)
    batch.add_argument("--send", action="store_true", help="Enviar somente com política Free autorizada")
    batch.add_argument("--local", action="store_true")
    batch.add_argument("--max-jobs", type=positive, default=2)
    batch.add_argument("--max-runtime", type=positive, default=300)
    batch.add_argument("--retry-rejected", action="store_true")
    batch.add_argument("--validate-model", action="store_true", help="Prova autorizada de capacidade de um modelo explícito")
    batch.add_argument("--whisper-model", help="Pasta local do modelo CTranslate2")
    batch.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    hybrid = sub.add_parser("hpe", help="Medir candidatos e planejar revisão audiovisual offline")
    hybrid.add_argument("manifest")
    hybrid.add_argument("--cache", required=True)
    hybrid.add_argument("--flow", choices=("dis", "farneback"), default="dis")
    hybrid.add_argument("--max-jobs", type=positive, default=3)
    hybrid.add_argument("--audio", action="store_true", help="Medir WAV local e candidatos de batida do mix")
    hybrid.add_argument("--whisper-model", help="Modelo local CTranslate2 para palavras e timestamps")
    review = sub.add_parser("review", help="Consolidar evidência e comparação revisada")
    review.add_argument("manifest")
    review.add_argument("--output", required=True)
    pending = sub.add_parser("queue", help="Mostrar fila e checkpoints sem revelar caminhos de mídia")
    pending.add_argument("--cache", required=True)
    reconcile = sub.add_parser("reconcile", help="Registrar evidência privada de utilização")
    reconcile.add_argument("report")
    reconcile.add_argument("--cache", required=True)
    health = sub.add_parser("probe", help="Executar diagnóstico mínimo de geração sem mídia")
    health.add_argument("manifest")
    health.add_argument("--cache", required=True)
    health.add_argument("--model", required=True, choices=FREE_MODELS)
    health.add_argument("--endpoint", required=True, choices=probe.ENDPOINTS)
    health.add_argument("--run-id", required=True)
    args = parser.parse_args()
    try:
        if args.command == "doctor":
            return doctor(args)
        if args.command in {"run", "resume"}:
            return run(args)
        if args.command == "hpe":
            for result in hpe.run(args.manifest, args.cache, args.flow, args.max_jobs, args.audio, args.whisper_model):
                emit(result)
            return 0
        if args.command == "probe":
            policy = read(private_path(args.manifest))["policy"]
            limits(policy)
            result = probe.run(private_path(args.cache), policy, args.model, args.endpoint, args.run_id)
            emit(result)
            return 0 if result["state"] == "complete" else 1
        if args.command == "queue":
            emit(queue.status(private_path(args.cache)))
            return 0
        if args.command == "reconcile":
            emit(queue.reconcile(private_path(args.cache), read(private_path(args.report))))
            return 0
        save(private_path(args.output), consolidate(read(private_path(args.manifest))))
        return 0
    except (ValueError, OSError, ImportError, KeyError, TypeError) as error:
        emit({"error": str(error) if isinstance(error, (ValueError, ImportError)) else type(error).__name__})
        return 1


if __name__ == "__main__":
    sys.exit(main())
