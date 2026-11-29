import json
import tempfile
import time
import unittest
from contextlib import nullcontext
from datetime import timezone
from pathlib import Path
from unittest.mock import Mock, patch

from . import gemini, queue
from .core import (
    CATEGORIES, MODEL, authorize, build_spec, checkpoint, circuit_result, digest, estimate, finish,
    reserve, save, validate_response,
)
from .review import consolidate


class PipelineTest(unittest.TestCase):
    def setUp(self):
        self.spec = build_spec({"phase": "visual", "start_s": 14, "end_s": 23,
                                "fps": 24, "resolution": "high"}, "a" * 64, 121)
        self.policy = {"project_scope": "test", "project_tier": "free", "max_seconds": 9,
                       "media": [{"sha256": "a" * 64, "phases": ["visual"], "models": [MODEL],
                                  "start_s": 14, "end_s": 23, "approval_reference": "test-only"}],
                       "rpm": 1, "rpd": 2, "tpm": 100000}
        self.response = {key: [] for key in CATEGORIES}

    def test_exact_scope_and_paid_denial(self):
        authorize(self.policy, self.spec)
        with self.assertRaises(ValueError):
            authorize({**self.policy, "project_tier": "paid"}, self.spec)
        with self.assertRaises(ValueError):
            authorize(self.policy, {**self.spec, "start_s": 13})
        with self.assertRaises(ValueError):
            authorize(self.policy, {**self.spec, "phase": "audio"})

    def test_wire_video_parameters_and_cache_identity(self):
        part = gemini.video_part("uri", "video/mp4", self.spec)
        self.assertEqual(part["resolution"], "high")
        self.assertEqual(part["processing"], {"type": "static", "start_offset": "0s",
                                             "end_offset": "9.000000s", "fps": 24, "content_layers": ["frames"]})
        self.assertNotEqual(digest(self.spec), digest({**self.spec, "fps": 12}))
        self.assertEqual(estimate(self.spec), 62528)
        agentic = build_spec({"phase": "global", "mode": "agentic"}, "a" * 64, 121)
        self.assertEqual(gemini.video_part("uri", "video/mp4", agentic)["processing"], "agentic")

    def test_response_rejects_invalid_timestamps(self):
        self.response["observations"] = [{"description": "corte", "evidence": "quadro", "start_s": 1, "end_s": 1}]
        self.assertEqual(validate_response(self.response, 9), self.response)
        for value in (float("nan"), 9, -1, True):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.response["observations"][0]["start_s"] = value
                validate_response(self.response, 9)

    @patch("references.multimodal.core.ZoneInfo", return_value=timezone.utc)
    def test_checkpoint_refuses_duplicates_and_scope_quota(self, _timezone):
        with tempfile.TemporaryDirectory() as folder:
            cache = Path(folder)
            deadline = time.time() + 60
            self.assertTrue(reserve(cache, "first", self.policy, 100, deadline, False))
            with self.assertRaises(ValueError):
                reserve(cache, "first", self.policy, 100, deadline, True)
            with self.assertRaises(ValueError):
                reserve(cache, "second", self.policy, 100, deadline, False)
            finish(cache, "first", "received", self.response, 20)
            self.assertEqual(checkpoint(cache, "first"), ("received", self.response))
            finish(cache, "first", "complete", self.response)
            self.assertFalse(reserve(cache, "first", self.policy, 100, deadline, False))

    def test_audio_uses_independent_file_and_structured_output(self):
        spec = build_spec({"phase": "audio", "start_s": 14, "end_s": 23}, "a" * 64, 121)
        files, api = Mock(), Mock()
        files.files.upload.return_value = Mock(name="uploaded", uri="uri", state=None)
        files.files.upload.return_value.name = "files/test"
        api.interactions.create.return_value = Mock(status="completed", usage=None,
                                                     output_text=json.dumps(self.response))
        files_context = nullcontext(files)
        api_context = nullcontext(api)
        received = Mock()
        with patch.object(gemini, "client", side_effect=[files_context, api_context, files_context]):
            envelope = gemini.run(Path("audio.wav"), spec, time.time() + 60, received)
        args = api.interactions.create.call_args.kwargs
        self.assertEqual(args["input"][0], {"type": "audio", "uri": "uri", "mime_type": "audio/wav"})
        self.assertFalse(args["store"])
        self.assertEqual(args["response_format"]["mime_type"], "application/json")
        self.assertEqual(gemini.decode(envelope, 9), self.response)
        files.files.delete.assert_called_once_with(name="files/test")
        received.assert_called_once()

    def test_generate_content_wire_static_agentic_and_wav(self):
        import httpx
        from google import genai
        from google.genai import types

        observed = []
        def respond(request):
            observed.append(json.loads(request.content))
            return httpx.Response(200, json={
                "candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": "{}"}]}}],
                "usageMetadata": {"promptTokenCount": 10, "candidatesTokenCount": 2, "thoughtsTokenCount": 3},
            })

        with httpx.Client(transport=httpx.MockTransport(respond)) as transport:
            opts = types.HttpOptions(api_version="v1beta", httpx_client=transport)
            with genai.Client(api_key="fake-key", http_options=opts) as api:
                for mime, spec in (
                    ("video/mp4", {**self.spec, "thinking_level": "low"}),
                    ("video/mp4", {**self.spec, "mode": "agentic", "fps": None}),
                    ("audio/wav", {**self.spec, "phase": "audio"}),
                ):
                    result = gemini.generate_content(api, "https://example.com/files/test", mime, spec)
                    _, incoming, _ = gemini.metering(result, MODEL, "generateContent")
                    self.assertEqual(incoming, 10)
        static, agentic, audio = [row["contents"][0]["parts"][0] for row in observed]
        self.assertEqual(static["mediaProcessing"], "STATIC")
        self.assertEqual(static["videoMetadata"]["fps"], 24)
        self.assertEqual(static["mediaResolution"]["level"], "MEDIA_RESOLUTION_HIGH")
        self.assertEqual(agentic["mediaProcessing"], "AGENTIC")
        self.assertNotIn("videoMetadata", agentic)
        self.assertEqual(audio["fileData"]["mime_type"], "audio/wav")
        self.assertNotIn("mediaResolution", audio)
        config = observed[0]["generationConfig"]
        self.assertEqual(config["thinkingConfig"]["thinking_level"], "LOW")
        self.assertEqual(config["maxOutputTokens"], 4096)
        self.assertEqual(config["responseMimeType"], "application/json")
        self.assertIn("responseJsonSchema", config)

    def test_generate_content_does_not_repeat_a_503(self):
        import httpx
        from google import genai

        attempts = []
        def respond(request):
            attempts.append(request.method)
            return httpx.Response(503, json={"error": {"code": 503, "message": "Unavailable"}})

        original = genai.Client
        with httpx.Client(transport=httpx.MockTransport(respond)) as transport:
            def with_transport(**options):
                options["http_options"].httpx_client = transport
                return original(**options)

            with patch.object(genai, "Client", side_effect=with_transport), \
                 patch.object(gemini, "credentials", return_value="fake-key"), gemini.client("v1beta") as api:
                with self.assertRaises(Exception) as caught:
                    gemini.generate_content(api, "https://example.com/files/test", "video/mp4", self.spec)
        self.assertEqual(gemini.http_status(caught.exception), 503)
        self.assertTrue(gemini.ProviderError("generateContent", caught.exception).generation_started)
        self.assertEqual(attempts, ["POST"])

    def test_generate_content_does_not_release_legacy_media_checkpoint(self):
        job = dict(phase="visual", start_s=14, end_s=23, fps=24, resolution="high")
        legacy = build_spec(job, "a" * 64, 121)
        self.assertEqual(build_spec({**job, "endpoint": "interactions"}, "a" * 64, 121), legacy)
        newer = build_spec({**job, "endpoint": "generateContent"}, "a" * 64, 121)
        self.assertNotEqual(digest(legacy), digest(newer))
        with tempfile.TemporaryDirectory() as folder:
            cache = Path(folder)
            media_path = Path("fixture.mp4")
            queue.register(cache, "legacy", legacy, media_path, "test")
            reserve(cache, "legacy", self.policy, 100, time.time() + 20, False, MODEL)
            queue.register(cache, "newer", newer, media_path, "test")
            with self.assertRaisesRegex(ValueError, "mesma mídia"):
                reserve(cache, "newer", self.policy, 100, time.time() + 20, False, MODEL)
            self.assertEqual(checkpoint(cache, "legacy"), ("submitted", None))

    def test_inline_media_uses_bytes_and_omits_resolution_override(self):
        import httpx
        from google import genai
        from google.genai import types

        observed = []

        def respond(request):
            observed.append(json.loads(request.content))
            return httpx.Response(200, json={"candidates": [{"finishReason": "STOP"}]})

        job = {"phase": "visual", "start_s": 14, "end_s": 23, "fps": 8,
               "transport": "inline", "endpoint": "generateContent", "resolution": "default"}
        spec = build_spec(job, "a" * 64, 121)
        with httpx.Client(transport=httpx.MockTransport(respond)) as transport:
            opts = types.HttpOptions(api_version="v1beta", httpx_client=transport)
            with genai.Client(api_key="fake-key", http_options=opts) as api:
                gemini.generate_content(api, b"synthetic", "video/mp4", spec)
        part = observed[0]["contents"][0]["parts"][0]
        self.assertIn("inlineData", part)
        self.assertNotIn("fileData", part)
        self.assertNotIn("mediaResolution", part)
        self.assertEqual(part["videoMetadata"]["fps"], 8)

    def test_authorized_comparison_keeps_historical_request_and_blocks_new_uncertainty(self):
        with tempfile.TemporaryDirectory() as folder:
            cache = Path(folder)
            media_path = Path("fixture.mp4")
            historical = "b" * 64
            model = "gemini-3.5-flash-lite"
            candidate = {**self.spec, "model": model, "endpoint": "generateContent", "transport": "inline"}
            policy = {**self.policy, "rpm": 10, "rpd": 10, "comparison": {
                "model": model, "approval_reference": "explicit approval", "prior_uncertain_keys": [historical],
            }}
            deadline = time.time() + 20
            queue.register(cache, historical, self.spec, media_path, "test")
            reserve(cache, historical, self.policy, 100, deadline, False, MODEL)
            queue.register(cache, "comparison", candidate, media_path, "test")
            self.assertTrue(reserve(cache, "comparison", policy, 100, deadline, False, model))
            self.assertEqual(checkpoint(cache, historical), ("submitted", None))
            queue.register(cache, "another", {**candidate, "fps": 8}, media_path, "test")
            with self.assertRaisesRegex(ValueError, "mesma mídia"):
                reserve(cache, "another", policy, 100, deadline, False, model)

    def test_provider_error_retains_http_status_without_details(self):
        raw = RuntimeError("sensitive response body")
        raw.status_code = 503
        failure = gemini.ProviderError("interactions.create", raw)
        self.assertEqual(failure.code, 503)
        self.assertTrue(failure.generation_started)
        self.assertNotIn("sensitive response body", str(failure))

    def test_interactions_issues_one_http_request_on_503(self):
        import httpx

        seen = []
        def unavailable(request):
            seen.append(request.method)
            return httpx.Response(503, json={"error": {"message": "Temporary outage"}})

        with patch.object(gemini, "credentials", return_value="fake-key"), gemini.client() as api:
            with httpx.Client(transport=httpx.MockTransport(unavailable)) as transport:
                api.interactions.sdk_configuration.client = transport
                with self.assertRaises(Exception) as caught:
                    api.interactions.create(model=MODEL, input="OK", store=False)
                self.assertEqual(gemini.http_status(caught.exception), 503)
        self.assertEqual(seen, ["POST"])

    @patch("references.multimodal.gemini.time.sleep")
    def test_read_retry_is_bounded(self, sleep):
        error = RuntimeError()
        error.status_code = 503
        operation = Mock(side_effect=[error, error, error])
        with self.assertRaises(RuntimeError):
            gemini.retry_read(operation, time.time() + 10)
        self.assertEqual(operation.call_count, 3)
        self.assertEqual(sleep.call_count, 2)

    def test_queue_keeps_identity_and_aggregate_never_releases(self):
        with tempfile.TemporaryDirectory() as folder:
            cache = Path(folder)
            key = queue.register(cache, "old", self.spec, Path("private.mp4"), "test")
            self.assertEqual(queue.register(cache, "new-sdk", self.spec, Path("other.mp4"), "test"), key)
            self.assertTrue(reserve(cache, key, self.policy, 100, time.time() + 20, False, MODEL))
            summary = {"kind": "aggregate", "evidence": "dashboard", "input_tokens": 1864,
                       "output_tokens": 0, "requests": 21, "http_503": 6}
            self.assertTrue(queue.reconcile(cache, summary)["recorded"])
            self.assertFalse(queue.reconcile(cache, summary)["recorded"])
            self.assertEqual(checkpoint(cache, key)[0], "submitted")
            with self.assertRaises(ValueError):
                reserve(cache, key, self.policy, 100, time.time() + 20, True, MODEL)
            self.assertEqual(queue.status(cache)["jobs"][0]["state"], "submitted")
            other = {**self.spec, "model": "gemini-3.8-flash"}
            queue.register(cache, "other-model", other, Path("private.mp4"), "test")
            with self.assertRaisesRegex(ValueError, "mesma mídia"):
                reserve(cache, "other-model", self.policy, 100, time.time() + 20, False, other["model"])
            individual = {"kind": "confirmed_unprocessed", "evidence": "individual provider record",
                          "key": key, "input_tokens": 0}
            queue.reconcile(cache, individual)
            self.assertEqual(checkpoint(cache, key)[0], "reconciled_unprocessed")
            policy = {**self.policy, "rpm": 2}
            self.assertTrue(reserve(cache, key, policy, 100, time.time() + 20, True, MODEL))
            self.assertEqual(len(queue.status(cache)["requests"]), 2)

    def test_circuit_and_model_limits(self):
        with tempfile.TemporaryDirectory() as folder:
            cache = Path(folder)
            deadline = time.time() + 30
            policy = {**self.policy, "rpm": 10, "rpd": 10, "model_limits": {MODEL: {"rpm": 1}}}
            reserve(cache, "first", policy, 100, deadline, False, MODEL)
            with self.assertRaisesRegex(ValueError, "modelo"):
                reserve(cache, "second", policy, 100, deadline, False, MODEL)
            alternate = "gemini-3.8-flash"
            circuit_result(cache, "test", alternate, "first", True)
            circuit_result(cache, "test", alternate, "second", True)
            with self.assertRaisesRegex(ValueError, "Circuito aberto"):
                reserve(cache, "third", policy, 100, deadline, False, alternate)

    def test_text_health_cannot_qualify_a_media_fallback(self):
        qualified = {**self.spec, "model": "gemini-3.5-flash-lite"}
        with self.assertRaisesRegex(ValueError, "qualidade"):
            authorize(self.policy, qualified)
        with self.assertRaisesRegex(ValueError, "Free"):
            authorize(self.policy, {**self.spec, "model": "gemini-4-carbon"})

    def test_review_preserves_unverified_model_observations(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "run.json"
            self.response["observations"] = [{"start_s": 2, "end_s": 2, "description": "corte", "evidence": "quadro"}]
            save(path, {"spec": self.spec, "analysis": self.response, "usage": {},
                        "latency_s": 1, "estimated_paid_equivalent_usd": None})
            reviewed = consolidate({"runs": {"api": str(path)}, "comparisons": {
                "api": [{"candidate_id": "api:0", "reference_s": 16.125}],
            }})
        self.assertEqual(reviewed["verified_facts"], [])
        self.assertEqual(reviewed["model_observations"][0]["start_source_s"], 16)
        self.assertEqual(reviewed["comparisons"]["api"]["mean_absolute_error_s"], 0.125)


if __name__ == "__main__":
    unittest.main()
