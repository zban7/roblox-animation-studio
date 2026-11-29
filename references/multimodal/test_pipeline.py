import json
import tempfile
import time
import unittest
from contextlib import nullcontext
from datetime import timezone
from pathlib import Path
from unittest.mock import Mock, patch

from . import gemini
from .core import (
    CATEGORIES, MODEL, authorize, build_spec, checkpoint, digest, estimate, finish,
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

    def test_provider_error_retains_http_status_without_details(self):
        raw = RuntimeError("sensitive response body")
        raw.status_code = 503
        failure = gemini.ProviderError("interactions.create", raw)
        self.assertEqual(failure.code, 503)
        self.assertTrue(failure.generation_started)
        self.assertNotIn("sensitive response body", str(failure))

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
