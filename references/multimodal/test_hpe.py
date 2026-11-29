import unittest
from unittest.mock import patch

import cv2
import numpy as np

from . import audio, hpe, tracking, vision


class VisualEvidenceTest(unittest.TestCase):
    def analyze(self, levels):
        frames = np.asarray([np.full((48, 32), level, np.uint8) for level in levels])
        pts = [(index + 400, 14 + index / 30) for index in range(len(frames))]
        return vision.composition(frames, pts)

    def test_cut_preserves_source_ordinal_and_pts(self):
        _, events = self.analyze([75] * 6 + [150] * 6)
        self.assertEqual([(event["kind"], event["frame"]) for event in events], [("cut", 406)])
        self.assertAlmostEqual(events[0]["source_s"], 14.2)

    def test_brief_brightness_return_is_a_flash_candidate(self):
        pairs, events = self.analyze([75] * 6 + [255] + [75] * 6)
        self.assertEqual([event["kind"] for event in events], ["flash"])
        self.assertEqual(sum(row["baseline_cut_candidate"] for row in pairs), 2)
        self.assertEqual(sum(row["cut_candidate"] for row in pairs), 0)

    def test_gradual_dark_transition_keeps_interval(self):
        _, events = self.analyze([0, 12, 28, 45, 58, 75, 88, 88])
        self.assertEqual([(event["kind"], event["direction"]) for event in events], [("fade", "in")])
        self.assertEqual(events[0]["start_source_s"], 14)

    def test_consistent_camera_translation_is_apparent_motion(self):
        rng = np.random.default_rng(7)
        first = rng.integers(0, 256, (96, 64), dtype=np.uint8)
        second = cv2.warpAffine(first, np.float32([[1, 0, 3], [0, 1, -2]]), (64, 96),
                                borderMode=cv2.BORDER_REFLECT)
        timeline = [(400, 14), (401, 14.05)]
        pairs = [{"cut_candidate": False, "flash_transition": False}]
        result = vision.motion_pairs(np.asarray([first, second]), timeline, pairs, "dis")[0]["motion"]
        self.assertIsNotNone(result["global_transform"])
        velocity = result["global_transform"]["center_velocity_px_s"]
        np.testing.assert_allclose(velocity, [60, -40], atol=3)

    def test_review_plan_covers_half_open_source_window(self):
        rows = [{"source_s": 14.9, "cut_candidate": True, "flash_transition": False, "motion": None}]
        windows = vision.detail_windows(rows, 14, 23)
        self.assertEqual([(w["start_s"], w["end_s"]) for w in windows], [(14, 17), (16, 19), (18, 21), (20, 23)])
        self.assertEqual([w["requested_review_fps"] for w in windows], [24, 8, 8, 8])

    def test_local_evidence_does_not_infer_review_coverage(self):
        frames = np.asarray([np.full((48, 32), 75, np.uint8)] * 2)
        spec = {"start_s": 14, "end_s": 15}
        with patch.object(hpe.media, "visual_frames", return_value=([(420, 14), (421, 14.04)], frames)):
            evidence = hpe.measure_visual(None, spec, {}, "dis")
        self.assertEqual(evidence["coverage"]["computed_frames"], 2)
        self.assertEqual(evidence["coverage"]["semantic_frames_reviewed"], 0)
        self.assertEqual(evidence["coverage"]["semantic_unreviewed"], [[14, 15]])

    def test_range_bounds_follow_source_duration(self):
        with self.assertRaisesRegex(ValueError, "timeline"):
            hpe.window_spec({"start_s": 14, "end_s": 23}, 22.9, "test")

    def test_region_follows_translation_and_stops_at_cut(self):
        rng = np.random.default_rng(12)
        first = rng.integers(0, 256, (96, 64), dtype=np.uint8)
        second = cv2.warpAffine(first, np.float32([[1, 0, 3], [0, 1, -2]]), (64, 96),
                                borderMode=cv2.BORDER_REFLECT)
        spec = tracking.region_specs([{"id": "face", "role": "face", "bbox": [.25, .25, .5, .5]}], 0, 1)[0]
        timeline = [(100 + index, index / 30) for index in range(4)]
        result = tracking.follow_region(np.asarray([first, second, first, second]), timeline, {102}, spec)
        self.assertEqual([row["status"] for row in result["frames"]], ["seed", "tracked", "lost", "untracked"])
        np.testing.assert_allclose(result["frames"][1]["bbox"][:2], [.25 + 3 / 64, .25 - 2 / 96], atol=.02)
        self.assertEqual(result["status"], "shot_boundary")

    def test_partial_anchors_preserve_unreviewed_candidates(self):
        pairs = [
            {"source_s": 1.2, "baseline_cut_candidate": True, "cut_candidate": True},
            {"source_s": 2.4, "baseline_cut_candidate": True, "cut_candidate": False},
        ]
        partial = hpe.compare_cuts(pairs, [1.2], False)["results"]["baseline"]
        self.assertEqual(partial["unmatched_candidate_source_s"], [2.4])
        self.assertIsNone(partial["false_positives"])
        complete = hpe.compare_cuts(pairs, [1.2], True)["results"]["baseline"]
        self.assertEqual(complete["false_positives"], 1)
        self.assertEqual(complete["precision"], .5)

    def test_sound_alignment_stays_a_candidate(self):
        events = [{"frame": 106, "kind": "cut", "source_s": 2.2}]
        result = hpe.nearby_onsets(events, [2.01, 2.26, 3])
        self.assertEqual(result[0]["offset_s"], .06)
        self.assertEqual(result[0]["status"], "requires_listening")

    def test_audio_detects_repeating_transients_with_source_offset(self):
        synthetic = np.zeros(audio.SAMPLE_RATE * 4, dtype=np.float32)
        signal = np.sin(np.arange(640) * 2 * np.pi * 500 / audio.SAMPLE_RATE)
        for frame in range(8000, len(synthetic), 8000):
            synthetic[frame:frame + len(signal)] = signal
        result = audio.features(synthetic, 14)
        self.assertAlmostEqual(result["tempo_candidate"]["bpm"], 120, delta=3)
        self.assertTrue(any(abs(event["source_s"] - 14.5) < .05 for event in result["acoustic_candidates"]))
        self.assertTrue(all(event["source_label"] is None for event in result["acoustic_candidates"]))
        self.assertEqual(result["energy_windows"][-1]["end_source_s"], 18)

    def test_silence_has_no_tempo_or_event_label(self):
        result = audio.features(np.zeros(audio.SAMPLE_RATE * 3), 5)
        self.assertIsNone(result["tempo_candidate"])
        self.assertEqual(result["acoustic_candidates"], [])
        self.assertEqual(result["energy_windows"][0]["relative_band_energy"], [None, None, None])


if __name__ == "__main__":
    unittest.main()
