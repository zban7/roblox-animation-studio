"""Gemini Developer API integration. Keep provider errors and media private."""
import ctypes
import json
import os
import time

from .core import MODEL, paid_equivalent, validate_response


class ProviderError(ValueError):
    def __init__(self, operation, error):
        self.generation_started = operation == "interactions.create"
        self.code = getattr(error, "status_code", None)
        if type(self.code) is not int:
            self.code = getattr(error, "code", None)
        self.code = self.code if type(self.code) is int else None
        super().__init__(f"Gemini {operation}: {type(error).__name__}, HTTP {self.code or 'indeterminado'}.")


def credentials():
    key = os.environ.get("GEMINI_API_KEY")
    if not key and os.name == "nt":
        import winreg

        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as registry:
                key = winreg.QueryValueEx(registry, "GEMINI_API_KEY")[0]
        except FileNotFoundError:
            pass
    if not key:
        raise ValueError("GEMINI_API_KEY indisponível.")
    return key


def cuda_status():
    if os.name != "nt":
        return {"runtime_dlls": "consulte o carregador do sistema"}
    libraries = ("cublas64_12.dll", "cublasLt64_12.dll", "cudnn64_9.dll")
    result = {}
    for name in libraries:
        try:
            ctypes.WinDLL(name)
        except OSError:
            result[name] = False
        else:
            result[name] = True
    return result


def client(version="v1", timeout=90):
    from google import genai
    from google.genai import types

    return genai.Client(vertexai=False, api_key=credentials(), http_options=types.HttpOptions(
        api_version=version, timeout=round(timeout * 1000),
        retry_options=types.HttpRetryOptions(attempts=1),
        base_url="https://generativelanguage.googleapis.com",
    ))


def discovery(model):
    try:
        with client("v1beta", timeout=20) as api:
            names = sorted(item.name for item in api.models.list() if item.name)
            try:
                item = api.models.get(model=model)
                model_lookup = {"name": item.name, "input_token_limit": item.input_token_limit,
                                "output_token_limit": item.output_token_limit}
            except Exception as error:
                model_lookup = {"status": str(ProviderError("models.get", error))}
        return {"models": names, "requested": model, "lookup": model_lookup, "generation_checked": False}
    except Exception as error:
        raise ProviderError("models.list", error) from None


def video_part(uri, mime, spec):
    processing = "agentic"
    if spec["mode"] == "static":
        # Local extraction already narrowed the server-visible data to this range.
        processing = {"type": "static", "start_offset": "0s",
                      "end_offset": f"{spec['end_s'] - spec['start_s']:.6f}s", "fps": spec["fps"]}
        if spec["phase"] == "visual":
            processing["content_layers"] = ["frames"]
    return {"type": "video", "uri": uri, "mime_type": mime,
            "processing": processing, "resolution": spec["resolution"]}


def metering(interaction, model):
    usage = getattr(interaction, "usage", None)
    counters = usage.model_dump(mode="json", exclude_none=True) if usage is not None else {}
    incoming = counters.get("total_input_tokens")
    outgoing = counters.get("total_output_tokens")
    thought = counters.get("total_thought_tokens", 0)
    tool_use = counters.get("total_tool_use_tokens", 0)
    cached = counters.get("total_cached_tokens", 0)
    if incoming is None or outgoing is None:
        return counters, None, None
    return counters, incoming + tool_use, paid_equivalent(model, incoming + tool_use, outgoing + thought, cached)


def run(path, spec, deadline, on_response):
    mime = "audio/wav" if spec["phase"] == "audio" else "video/mp4"
    remote_name = None
    cleanup = "not_uploaded"
    operation = "files.upload"

    def remaining():
        left = deadline - time.time()
        if left < 1:
            raise TimeoutError()
        return min(left, 120)

    try:
        with client("v1beta", timeout=min(remaining(), 30)) as files:
            try:
                uploaded = files.files.upload(file=path, config={"mime_type": mime, "display_name": "analysis-window"})
                remote_name = uploaded.name
                operation = "files.get"
                while getattr(uploaded.state, "name", None) == "PROCESSING":
                    time.sleep(min(1, remaining()))
                    with client("v1beta", timeout=min(remaining(), 10)) as polling:
                        uploaded = polling.files.get(name=remote_name)
                if getattr(uploaded.state, "name", None) not in (None, "ACTIVE") or not uploaded.uri:
                    raise ValueError("Arquivo não ficou ativo.")
                operation = "interactions.create"
                media = ({"type": "audio", "uri": uploaded.uri, "mime_type": mime} if mime.startswith("audio/")
                         else video_part(uploaded.uri, mime, spec))
                with client(timeout=remaining()) as api:
                    begun = time.monotonic()
                    response = api.interactions.create(
                        model=spec["model"], input=[media, {"type": "text", "text": spec["prompt"]}],
                        store=False, generation_config={"max_output_tokens": spec["max_output_tokens"]},
                        response_format={"type": "text", "mime_type": "application/json", "schema": spec["schema"]},
                    )
                elapsed = round(time.monotonic() - begun, 3)
                counters, input_tokens, equivalent = metering(response, spec["model"])
                envelope = {"spec": spec, "usage": counters, "latency_s": elapsed,
                            "estimated_paid_equivalent_usd": equivalent, "provider_status": getattr(response.status, "value", response.status),
                            "output_text": response.output_text}
                on_response("received", envelope, input_tokens)
            finally:
                if remote_name:
                    try:
                        with client("v1beta", timeout=10) as cleanup_client:
                            cleanup_client.files.delete(name=remote_name)
                        cleanup = "deleted"
                    except Exception:
                        cleanup = "delete_failed"
    except Exception as error:
        raise ProviderError(operation, error) from None
    envelope["remote_cleanup"] = cleanup
    return envelope


def decode(envelope, duration):
    if envelope["provider_status"] != "completed":
        raise ValueError("A execução remota não terminou com status completed.")
    return validate_response(json.loads(envelope["output_text"] or ""), duration)
