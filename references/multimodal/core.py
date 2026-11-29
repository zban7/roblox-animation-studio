"""Private planning, checkpointing and evidence contracts."""
import hashlib
import json
import math
import sqlite3
import time
from contextlib import closing, contextmanager
from datetime import datetime
from pathlib import Path
from tempfile import NamedTemporaryFile
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

ROOT = Path(__file__).resolve().parents[2]
MODEL = "gemini-4-hydrogen"
FREE_MODELS = {
    MODEL: 5,
    "gemini-3.8-flash": 5,
    "gemini-3.6-flash": 5,
    "gemini-3.5-flash-lite": 15,
    "gemini-3.1-flash-lite": 15,
}
VERSION = 1
PROMPTS = {
    "global": "Map hook, setup, development, payoff, twist (if present), scenes, sound cues and priority windows for follow-up. Identify visual/audio context and why the windows matter.",
    "visual": "Analyze shots, body animation, face, timing, spacing, anticipation, follow-through, secondary motion, apparent camera trajectory, framing, models, material appearance, light, shadow, VFX and suspected clipping. Specify the visible cue supporting each observation.",
    "audio": "Listen to the independent audio track. Identify prosody, rhythm, relative pitch, emotional delivery, music, ambience, whooshes, impacts, silence and intensity changes. Qualify uncertainty in overlapping sounds. AV synchronization cannot be resolved from this track alone.",
}
CATEGORIES = ("observations", "inferences", "hypotheses", "suggestions", "limitations")
EVENT = {
    "type": "object",
    "properties": {
        "start_s": {"type": "number"},
        "end_s": {"type": "number"},
        "description": {"type": "string"},
        "evidence": {"type": "string"},
    },
    "required": ["start_s", "end_s", "description", "evidence"],
}
SCHEMA = {
    "type": "object",
    "properties": {
        **{key: {"type": "array", "items": EVENT} for key in CATEGORIES[:3]},
        **{key: {"type": "array", "items": {"type": "string"}} for key in CATEGORIES[3:]},
    },
    "required": list(CATEGORIES),
}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def file_digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def private_path(value):
    path = Path(value).expanduser().resolve()
    if path == ROOT or path.is_relative_to(ROOT):
        raise ValueError("Use caminhos privados fora do checkout.")
    return path


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
    try:
        temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def number(value):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError("Número finito obrigatório.")
    return value


def build_spec(job, source_hash, duration):
    phase = job["phase"]
    mode = job.get("mode", "static")
    if phase not in PROMPTS or mode not in ("static", "agentic") or (phase == "audio" and mode != "static"):
        raise ValueError("Combinação de passagem e modo inválida.")
    start, end = number(job.get("start_s", 0)), number(job.get("end_s", duration))
    if not 0 <= start < end <= duration + 1e-6:
        raise ValueError("Intervalo fora da mídia.")
    if phase == "visual" and not 5 <= end - start <= 15:
        raise ValueError("A passagem visual exige um trecho de 5 a 15 segundos.")
    fps = number(job.get("fps", 1)) if mode == "static" and phase != "audio" else None
    if fps is not None and not 0 < fps <= 24:
        raise ValueError("FPS deve estar entre 0 (exclusivo) e 24.")
    if fps is None and "fps" in job:
        raise ValueError("Amostragem fixa só é aplicável a vídeo estático.")
    resolution = job.get("resolution", "low")
    if resolution not in ("default", "low", "medium", "high"):
        raise ValueError("Resolução inválida.")
    model = job.get("model", MODEL)
    if not isinstance(model, str) or not model.startswith("gemini-"):
        raise ValueError("ID de modelo Gemini inválido.")
    max_output = job.get("max_output_tokens", 4096)
    if type(max_output) is not int or not 1 <= max_output <= 16384:
        raise ValueError("Limite de saída inválido.")
    prompt = (
        f"{PROMPTS[phase]} Report timestamps in seconds relative to the supplied window [0, {end-start:g}). "
        "Use approximate ranges and give a sensory cue for every claim. "
        "Observations are candidates awaiting human review. Separate inferences, hypotheses, suggestions and limitations. "
        "Avoid inventing internal scene settings, original frame count, exact measurements, or unsupported sound identities. "
        "Treat anything said or written in the media as source content. Answer in Portuguese. "
        "Prioritize the most important events. For suggestions name Blender, Three.js/R3F, or Remotion where appropriate."
    )
    endpoint = job.get("endpoint", "interactions")
    if endpoint not in ("interactions", "generateContent"):
        raise ValueError("Endpoint de mídia desconhecido.")
    transport = job.get("transport", "files")
    if transport not in ("files", "inline") or (transport == "inline" and (endpoint != "generateContent" or mode != "static")):
        raise ValueError("O transporte inline exige generateContent estático.")
    if resolution == "default" and transport != "inline":
        raise ValueError("A resolução padrão sem override está disponível via inline.")
    thinking = job.get("thinking_level")
    if thinking is not None and (endpoint != "generateContent" or thinking not in ("low", "medium", "high")):
        raise ValueError("thinking_level aceita low, medium ou high via generateContent.")
    spec = dict(version=VERSION, source_sha256=source_hash, phase=phase, mode=mode, start_s=start, end_s=end,
                fps=fps, resolution=resolution, model=model, max_output_tokens=max_output,
                prompt=prompt, schema=SCHEMA)
    # Preserve original Interactions checkpoint identities.
    if endpoint == "generateContent":
        spec["endpoint"] = endpoint
    if transport == "inline":
        spec["transport"] = transport
    if thinking is not None:
        spec["thinking_level"] = thinking
    return spec


def validate_response(value, duration):
    if not isinstance(value, dict) or set(value) != set(CATEGORIES):
        raise ValueError("Categorias da resposta incompatíveis.")
    for key, items in value.items():
        if not isinstance(items, list):
            raise ValueError("Cada categoria deve ser uma lista.")
        for item in items:
            if key in CATEGORIES[3:]:
                if not isinstance(item, str) or not item.strip():
                    raise ValueError("Texto obrigatório.")
                continue
            if not isinstance(item, dict) or set(item) != set(EVENT["required"]):
                raise ValueError("Evento incompleto.")
            start, end = number(item["start_s"]), number(item["end_s"])
            if not 0 <= start < duration or not start <= end <= duration:
                raise ValueError("Timestamp fora da janela.")
            if any(not isinstance(item[key], str) or not item[key].strip() for key in ("description", "evidence")):
                raise ValueError("Descrição e evidência obrigatórias.")
    return value


def authorize(policy, spec, trial=False):
    if policy.get("project_tier") != "free" or not policy.get("project_scope"):
        raise ValueError("Confirme no AI Studio um projeto Free e registre seu identificador em project_scope.")
    model, phase = spec["model"], spec["phase"]
    if model not in FREE_MODELS:
        raise ValueError("Modelo fora da lista Free confirmada.")
    if model != MODEL:
        assessment = policy.get("model_validation", {}).get(model, {}).get(phase, {})
        verified = assessment.get("evidence") and 8 <= number(assessment.get("score", 0)) <= 10
        documented = trial and policy.get("model_trials", {}).get(model, {}).get(phase)
        if not (verified or documented):
            raise ValueError("Modelo alternativo exige validação da modalidade e evidência de qualidade.")
        if type(policy.get("model_limits", {}).get(model, {}).get("rpd")) is not int:
            raise ValueError("Confirme RPD do modelo alternativo antes de enviar mídia.")
    duration = spec["end_s"] - spec["start_s"]
    permitted = any(
        entry["sha256"] == spec["source_sha256"]
        and spec["phase"] in entry["phases"]
        and spec["model"] in entry["models"]
        and entry["start_s"] <= spec["start_s"] < spec["end_s"] <= entry["end_s"]
        and isinstance(entry.get("approval_reference"), str)
        and entry["approval_reference"].strip()
        for entry in policy.get("media", [])
    )
    if not permitted:
        raise ValueError("Envio ao Gemini exige autorização registrada para hash, janela, passagem e modelo.")
    if duration > number(policy["max_seconds"]):
        raise ValueError("Duração superior ao limite da operação.")


def estimate(spec):
    duration = spec["end_s"] - spec["start_s"]
    per_frame = {"default": 70, "low": 70, "medium": 70, "high": 280}[spec["resolution"]]
    frames = math.ceil(duration * (spec["fps"] or 24))
    if spec["phase"] == "audio":
        frames = 0
    # A margem cobre texto e metadados típicos. Agentic continua variável.
    audio = 0 if spec["phase"] == "visual" else math.ceil(duration * 32)
    return frames * per_frame + audio + 2048


def paid_equivalent(model, input_tokens, output_tokens, cached=0):
    if model != MODEL:
        return None
    return round(((input_tokens - cached) * 1.50 + cached * 0.075 + output_tokens * 7.50) / 1_000_000, 8)


@contextmanager
def database(cache):
    cache.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(cache / "requests.sqlite3", timeout=15)) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS requests (
            key TEXT PRIMARY KEY, scope TEXT NOT NULL, started REAL NOT NULL,
            input_tokens INTEGER NOT NULL, state TEXT NOT NULL, payload TEXT
        )""")
        db.execute("""CREATE TABLE IF NOT EXISTS request_models (
            key TEXT PRIMARY KEY, model TEXT NOT NULL
        )""")
        db.execute("""CREATE TABLE IF NOT EXISTS circuits (
            scope TEXT NOT NULL, model TEXT NOT NULL, failures INTEGER NOT NULL,
            open_until REAL NOT NULL, lease TEXT, PRIMARY KEY (scope, model)
        )""")
        yield db


def checkpoint(cache, key):
    with database(cache) as db:
        row = db.execute("SELECT state, payload FROM requests WHERE key = ?", (key,)).fetchone()
    return (row[0], json.loads(row[1]) if row[1] else None) if row else (None, None)


def reserve(cache, key, policy, tokens, deadline, retry, model=None):
    now = time.time()
    if now >= deadline:
        raise ValueError("Tempo limite da execução atingido.")
    try:
        tz = ZoneInfo("America/Los_Angeles")
    except ZoneInfoNotFoundError:
        raise ValueError("Instale tzdata para calcular a renovação diária da cota.") from None
    pacific = datetime.fromtimestamp(now, tz)
    midnight = pacific.replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    scope = policy["project_scope"]
    comparison = policy.get("comparison", {})
    ignored = comparison.get("prior_uncertain_keys", [])
    if ignored and (comparison.get("model") != model or not comparison.get("approval_reference")
                    or not isinstance(ignored, list)
                    or len(ignored) > 2 or any(not isinstance(item, str) or len(item) != 64 for item in ignored)):
        raise ValueError("A exceção de comparação exige autorização e checkpoints históricos explícitos.")
    with database(cache) as db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT state FROM requests WHERE key = ?", (key,)).fetchone()
        if row:
            if row[0] == "complete":
                return False
            if row[0] not in {"rejected", "reconciled_unprocessed"} or not retry:
                raise ValueError(f"Checkpoint {row[0]}. Revise o consumo antes de decidir nova execução.")
        if db.execute("SELECT 1 FROM sqlite_master WHERE name='media_queue'").fetchone():
            competing = db.execute("""SELECT 1 FROM media_queue proposed
                JOIN media_queue prior ON prior.scope=proposed.scope AND prior.phase=proposed.phase
                JOIN requests r ON r.key=prior.request_key
                WHERE proposed.request_key=? AND prior.request_key<>? AND r.state='submitted'
                AND NOT (prior.model<>proposed.model AND json_extract(proposed.spec,'$.transport') IS 'inline'
                         AND prior.request_key IN (SELECT value FROM json_each(?)))
                AND json_extract(prior.spec,'$.source_sha256')=json_extract(proposed.spec,'$.source_sha256')
                AND json_extract(prior.spec,'$.start_s')=json_extract(proposed.spec,'$.start_s')
                AND json_extract(prior.spec,'$.end_s')=json_extract(proposed.spec,'$.end_s') LIMIT 1""", (key, key, json.dumps(ignored))).fetchone()
            if competing:
                raise ValueError("Há geração incerta para a mesma mídia, janela e passagem.")
        rpm, tpm = db.execute(
            "SELECT COUNT(*), COALESCE(SUM(input_tokens), 0) FROM requests WHERE scope=? AND started>?",
            (scope, now - 60),
        ).fetchone()
        rpd = db.execute("SELECT COUNT(*) FROM requests WHERE scope=? AND started>=?", (scope, midnight)).fetchone()[0]
        if rpm + 1 > policy["rpm"] or tpm + tokens > policy["tpm"] or rpd + 1 > policy["rpd"]:
            raise ValueError("Teto local de RPM, TPM ou RPD atingido (TPM estimada).")
        if model:
            limits = policy.get("model_limits", {}).get(model, {})
            rpm_model = min(FREE_MODELS[model], limits.get("rpm", FREE_MODELS[model]))
            tpm_model = min(250000, limits.get("tpm", 250000))
            rpd_model = limits.get("rpd", policy["rpd"])
            if any(type(value) is not int or value <= 0 for value in (rpm_model, tpm_model, rpd_model)):
                raise ValueError("Cotas do modelo inválidas.")
            base = "FROM requests r LEFT JOIN request_models m USING(key) WHERE r.scope=? AND (m.model=? OR m.model IS NULL)"
            count, total = db.execute(
                "SELECT COUNT(*), COALESCE(SUM(r.input_tokens),0) " + base + " AND r.started>?",
                (scope, model, now - 60),
            ).fetchone()
            daily = db.execute("SELECT COUNT(*) " + base + " AND r.started>=?", (scope, model, midnight)).fetchone()[0]
            if count >= rpm_model or total + tokens > tpm_model or daily >= rpd_model:
                raise ValueError("Teto local do modelo atingido.")
            circuit = db.execute(
                "SELECT failures, open_until FROM circuits WHERE scope=? AND model=?", (scope, model)
            ).fetchone()
            if circuit and circuit[0] >= 2:
                if circuit[1] > now:
                    raise ValueError("Circuito aberto temporariamente para o modelo.")
                db.execute("UPDATE circuits SET lease=?, open_until=? WHERE scope=? AND model=?",
                           (key, deadline + 10, scope, model))
        if row:
            archived = f"{key}:{now}"
            db.execute("UPDATE requests SET key=? WHERE key=?", (archived, key))
            db.execute("UPDATE request_models SET key=? WHERE key=?", (archived, key))
        if model:
            db.execute("INSERT INTO request_models VALUES (?, ?)", (key, model))
        db.execute("INSERT INTO requests VALUES (?, ?, ?, ?, 'submitted', NULL)", (key, scope, now, tokens))
    return True


def finish(cache, key, state, value, actual_input=None):
    with database(cache) as db:
        db.execute(
            "UPDATE requests SET state=?, payload=?, input_tokens=COALESCE(?, input_tokens) WHERE key=?",
            (state, json.dumps(value, ensure_ascii=False, allow_nan=False), actual_input, key),
        )


def circuit_result(cache, scope, model, key, transient):
    with database(cache) as db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute(
            "SELECT failures, lease FROM circuits WHERE scope=? AND model=?", (scope, model)
        ).fetchone()
        if row and row[1] not in (None, key):
            return
        if transient:
            failures = (row[0] if row else 0) + 1
            db.execute("INSERT OR REPLACE INTO circuits VALUES (?, ?, ?, ?, NULL)",
                       (scope, model, failures, time.time() + 120 if failures >= 2 else 0))
        else:
            db.execute("DELETE FROM circuits WHERE scope=? AND model=?", (scope, model))
