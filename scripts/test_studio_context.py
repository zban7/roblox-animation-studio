import hashlib
from pathlib import Path
import tempfile
import unittest

from studio_context import verified_context


def sha(data):
    return hashlib.sha256(data).hexdigest()


class StudioContextTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.baseline = b"verdict=inconclusive\r\nmissing_audio_pts\r\n"
        (self.root / "verdict.txt").write_bytes(self.baseline)
        (self.root / "gate.dat").write_bytes(b"fixed")
        self.manifest = (f"{sha(self.baseline)}  verdict.txt\n{sha(b'fixed')}  gate.dat\n").encode()
        (self.root / "MANIFEST.sha256").write_bytes(self.manifest)

    def load(self, *selected):
        return verified_context(self.root, "MANIFEST.sha256", sha(self.manifest), selected)

    def test_reads_exact_gate_text_and_shows_origin(self):
        result = self.load("verdict.txt")
        self.assertEqual(result["manifest_sha256"], sha(self.manifest))
        self.assertEqual(result["verified_files"], 2)
        self.assertEqual(result["documents"], {
            "verdict.txt": {"sha256": sha(self.baseline), "text": self.baseline.decode()}
        })

    def test_index_does_not_load_content(self):
        self.assertEqual(self.load()["available_sources"], ["verdict.txt", "gate.dat"])

    def test_missing_or_duplicate_requested_source_is_rejected(self):
        for selection in (("missing.txt",), ("verdict.txt", "verdict.txt")):
            with self.subTest(selection=selection), self.assertRaisesRegex(ValueError, "distinct"):
                self.load(*selection)

    def test_any_change_to_gate_input_invalidates_reuse(self):
        (self.root / "gate.dat").write_bytes(b"less strict")
        with self.assertRaisesRegex(ValueError, "checkpoint changed"):
            self.load("verdict.txt")

    def test_change_to_required_evidence_invalidates_reuse(self):
        (self.root / "verdict.txt").write_bytes(b"verdict=confirmed")
        with self.assertRaisesRegex(ValueError, "checkpoint changed"):
            self.load("verdict.txt")

    def test_new_manifest_cannot_replace_trusted_pin(self):
        (self.root / "MANIFEST.sha256").write_bytes(self.manifest + b"\n")
        with self.assertRaisesRegex(ValueError, "manifest changed"):
            self.load("verdict.txt")

    def test_outside_paths_are_rejected_even_if_in_manifest(self):
        for name in ("../outside", "dir/../../outside", "C:/outside", "C:outside"):
            with self.subTest(name=name):
                self.manifest = f"{sha(b'fixed')}  {name}\n".encode()
                (self.root / "MANIFEST.sha256").write_bytes(self.manifest)
                with self.assertRaisesRegex(ValueError, "invalid checkpoint path"):
                    self.load(name)

    def test_duplicate_manifest_entries_are_rejected(self):
        self.manifest += f"{sha(b'fixed')}  gate.dat\n".encode()
        (self.root / "MANIFEST.sha256").write_bytes(self.manifest)
        with self.assertRaisesRegex(ValueError, "duplicate manifest path"):
            self.load("verdict.txt")


if __name__ == "__main__":
    unittest.main()
