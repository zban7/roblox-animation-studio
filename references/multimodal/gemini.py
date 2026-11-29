"""Gemini Developer API integration. Keep provider errors and media private."""
import ctypes
import json
import os
import random
import time

from .core import MODEL, paid_equivalent, validate_response


TEMPORARY_HTTP = {408, 500, 502, 503, 504}


def http_status(error):
    for field in ("status_code", "code"):
        code = getattr(error, field, None)
        if type(code) is int:
            return code
    return None


def temporary(error):
    return (http_status(error) in TEMPORARY_HTTP or
            any(cls.__name__ in {"TransportError", "TimeoutException", "TimeoutError", "APITimeoutError", "APIConnectionError"}
                for cls in type(error).__mro__))


def retry_read(operation, deadline):
    for attempt in range(3):
        try:
            return operation()
        except Exception as error:
            pause = random.uniform(0.25, 0.75) * 2**attempt
            if attempt == 2 or not temporary(error) or time.time() + pause >= deadline:
                raise
            time.sleep(pause)


class ProviderError(ValueError):
    def __init__(self, operation, error, elapsed=None):
        self.generation_started = operation in {"interactions.create", "generateContent"}
        self.code = http_status(error)
        self.transient = temporary(error)
        self.elapsed = elapsed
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

    api = genai.Client(vertexai=False, api_key=credentials(), http_options=types.HttpOptions(
        api_version=version, timeout=round(timeout * 1000),
        retry_options=types.HttpRetryOptions(attempts=1),
        base_url="https://generativelanguage.googleapis.com",
    ))
    # The pinned SDK's generated Interactions client has its own retry
    # configuration, independent of HttpRetryOptions used by Models/Files.
    api.interactions.sdk_configuration.retry_config = None
    return api


def discovery(model):
    try:
        with client("v1beta", timeout=20) as api:
            names = retry_read(lambda: sorted(item.name for item in api.models.list() if item.name), time.time() + 45)
            try:
                item = retry_read(lambda: api.models.get(model=model), time.time() + 45)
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


def generate_content(api, uri, mime, spec):
    from google.genai import types

    inline = isinstance(uri, bytes)
    part = (types.Part.from_bytes(data=uri, mime_type=mime) if inline
            else types.Part(file_data=types.FileData(file_uri=uri, mime_type=mime)))
    if mime == "video/mp4":
        if spec["resolution"] != "default":
            part.media_resolution = types.PartMediaResolution(level=f"MEDIA_RESOLUTION_{spec['resolution'].upper()}")
        if not inline:
            part.media_processing = spec["mode"].upper()
        if spec["mode"] == "static":
            part.video_metadata = types.VideoMetadata(
                fps=spec["fps"], start_offset="0s", end_offset=f"{spec['end_s'] - spec['start_s']:.6f}s"
            )
    thinking = spec.get("thinking_level")
    config = types.GenerateContentConfig(
        max_output_tokens=spec["max_output_tokens"], response_mime_type="application/json",
        response_json_schema=spec["schema"], store=False, automatic_continuation=False,
        thinking_config=types.ThinkingConfig(thinking_level=thinking.upper()) if thinking else None,
    )
    return api.models.generate_content(model=spec["model"], contents=[part, spec["prompt"]], config=config)


def metering(interaction, model, endpoint="interactions"):
    if endpoint == "generateContent":
        fields = ("prompt_token_count", "candidates_token_count", "thoughts_token_count",
                  "tool_use_prompt_token_count", "cached_content_token_count")
        usage = interaction.usage_metadata
    else:
        fields = ("total_input_tokens", "total_output_tokens", "total_thought_tokens",
                  "total_tool_use_tokens", "total_cached_tokens")
        usage = getattr(interaction, "usage", None)
    counters = usage.model_dump(mode="json", exclude_none=True) if usage is not None else {}
    incoming, outgoing = (counters.get(field) for field in fields[:2])
    thought, tool_use, cached = (counters.get(field, 0) for field in fields[2:])
    if incoming is None:
        return counters, None, None
    if outgoing is None:
        return counters, incoming + tool_use, None
    return counters, incoming + tool_use, paid_equivalent(model, incoming + tool_use, outgoing + thought, cached)


def run_inline(path, mime, spec, deadline, on_response):
    # Account for base64 expansion under the conservative 20 MB request cap.
    if path.stat().st_size >= 14_000_000:
        raise ProviderError("inline.prepare", ValueError("Recorte excede o limite inline local."))
    data = path.read_bytes()
    left = deadline - time.time()
    if left < 1:
        raise ProviderError("inline.prepare", TimeoutError())
    with client("v1beta", timeout=min(left, 120)) as api:
        begun = time.monotonic()
        try:
            response = generate_content(api, data, mime, spec)
            elapsed = round(time.monotonic() - begun, 3)
            reason = response.candidates[0].finish_reason if response.candidates else None
            counters, incoming, equivalent = metering(response, spec["model"], "generateContent")
            result = {"spec": spec, "usage": counters, "latency_s": elapsed, "http": 200,
                      "endpoint": "generateContent", "api_version": "v1beta", "transport": "inline",
                      "finish_reason": getattr(reason, "value", reason), "remote_cleanup": "not_uploaded",
                      "provider_status": "completed" if reason == "STOP" else "incomplete",
                      "estimated_paid_equivalent_usd": equivalent, "output_text": response.text}
            on_response("received", result, incoming)
            return result
        except Exception as error:
            raise ProviderError("generateContent", error, round(time.monotonic() - begun, 3)) from None


def run(path, spec, deadline, on_response):
    mime = "audio/wav" if spec["phase"] == "audio" else "video/mp4"
    if spec.get("transport") == "inline":
        return run_inline(path, mime, spec, deadline, on_response)
    remote_name = None
    cleanup = "not_uploaded"
    operation = "files.upload"
    begun = None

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
                    def poll():
                        with client("v1beta", timeout=min(remaining(), 10)) as polling:
                            return polling.files.get(name=remote_name)
                    uploaded = retry_read(poll, deadline)
                if getattr(uploaded.state, "name", None) not in (None, "ACTIVE") or not uploaded.uri:
                    raise ValueError("Arquivo não ficou ativo.")
                endpoint = spec.get("endpoint", "interactions")
                version = "v1beta" if endpoint == "generateContent" else "v1"
                operation = "generateContent" if endpoint == "generateContent" else "interactions.create"
                with client(version, timeout=remaining()) as api:
                    begun = time.monotonic()
                    if endpoint == "generateContent":
                        response = generate_content(api, uploaded.uri, mime, spec)
                        reason = response.candidates[0].finish_reason if response.candidates else None
                        status = "completed" if reason == "STOP" else "incomplete"
                        output = response.text
                        finish_reason = getattr(reason, "value", reason)
                    else:
                        media = ({"type": "audio", "uri": uploaded.uri, "mime_type": mime} if mime.startswith("audio/")
                                 else video_part(uploaded.uri, mime, spec))
                        response = api.interactions.create(
                            model=spec["model"], input=[media, {"type": "text", "text": spec["prompt"]}],
                            store=False, generation_config={"max_output_tokens": spec["max_output_tokens"]},
                            response_format={"type": "text", "mime_type": "application/json", "schema": spec["schema"]},
                        )
                        status = getattr(response.status, "value", response.status)
                        output = response.output_text
                        finish_reason = None
                elapsed = round(time.monotonic() - begun, 3)
                counters, input_tokens, equivalent = metering(response, spec["model"], endpoint)
                envelope = {"spec": spec, "usage": counters, "latency_s": elapsed, "http": 200,
                            "endpoint": endpoint, "api_version": version, "finish_reason": finish_reason,
                            "estimated_paid_equivalent_usd": equivalent, "provider_status": status,
                            "output_text": output}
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
        elapsed = round(time.monotonic() - begun, 3) if begun is not None else None
        raise ProviderError(operation, error, elapsed) from None
    envelope["remote_cleanup"] = cleanup
    return envelope


def decode(envelope, duration):
    if envelope["provider_status"] != "completed":
        raise ValueError("A execução remota não terminou com status completed.")
    return validate_response(json.loads(envelope["output_text"] or ""), duration)
