"""One explicitly budgeted, text-only request for a generation endpoint."""
from time import monotonic, time

from . import gemini
from .core import FREE_MODELS, checkpoint, circuit_result, digest, finish, reserve

ENDPOINTS = {"interactions": "v1", "generateContent": "v1beta"}


def run(cache, policy, model, endpoint, run_id):
    if policy.get("project_tier") != "free" or model not in FREE_MODELS:
        raise ValueError("Diagnóstico permitido apenas para um modelo Free confirmado.")
    key = digest(["text-probe", policy["project_scope"], model, endpoint, run_id])
    existing, record = checkpoint(cache, key)
    if existing:
        return {**(record or {}), "state": existing, "cached": True}
    version = ENDPOINTS[endpoint]
    record = dict(model=model, endpoint=endpoint, version=version, http=None, tokens=None)
    with gemini.client(version, timeout=35) as api:
        if endpoint == "generateContent":
            metadata = gemini.retry_read(lambda: api.models.get(model=model), time() + 45)
            if "generateContent" not in (metadata.supported_actions or []):
                return {**record, "state": "unsupported"}
        if not reserve(cache, key, policy, 256, time() + 5, False, model):
            return {**record, "state": "complete", "cached": True}
        started = monotonic()
        try:
            if endpoint == "interactions":
                response = api.interactions.create(model=model, input="Reply exactly OK.", store=False,
                                                   generation_config={"max_output_tokens": 64})
                answer, usage = response.output_text, response.usage
            else:
                response = api.models.generate_content(model=model, contents="Reply exactly OK.",
                                                       config={"max_output_tokens": 64})
                answer, usage = response.text, response.usage_metadata
            record.update(http=200, latency_s=round(monotonic()-started, 3),
                          exact=bool(answer and answer.strip() == "OK"),
                          tokens=usage.model_dump(mode="json", exclude_none=True) if usage else None)
        except Exception as error:
            code = gemini.http_status(error)
            state = "rejected" if code in {400, 401, 403, 404, 429} else "submitted"
            record.update(http=code, latency_s=round(monotonic()-started, 3), error=type(error).__name__)
            finish(cache, key, state, record)
            circuit_result(cache, policy["project_scope"], model, key, gemini.temporary(error))
            return {**record, "state": state}
    tokens = record["tokens"] or {}
    incoming = tokens.get("total_input_tokens", tokens.get("prompt_token_count"))
    finish(cache, key, "complete", record, incoming)
    circuit_result(cache, policy["project_scope"], model, key, False)
    return {**record, "state": "complete"}
