from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

from audit import audit


class AuditTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.metadata = Path(directory.name) / "capture_42.ini"
        self.metadata.write_text("[frame]\nframenumber=42\nwidth=2\nheight=2\n")
        self.write_map("z", (2, 2), [1024, 0, 0, 1024])
        self.write_map("state", (2, 2), [0, 2, 0, 0])

    def write_map(self, name, size, values):
        path = self.metadata.with_name(f"capture_42-{name}.png")
        pixels = struct.pack(f"<{len(values)}H", *values)
        Image.frombytes("I;16", size, pixels).save(path)

    def test_counts_without_double_counting(self):
        self.assertEqual(audit(self.metadata), {
            "frame": 42, "pixels": 4, "state_flagged": 1,
            "zero_depth_unflagged": 1, "usable_fraction": 0.5,
        })

    def test_geometry_mismatch(self):
        self.write_map("state", (1, 1), [0])
        with self.assertRaisesRegex(ValueError, "dimensions"):
            audit(self.metadata)

    def test_cli_threshold(self):
        for threshold, exit_code in [("0.5", 0), ("0.51", 1)]:
            with self.subTest(threshold=threshold):
                result = subprocess.run(
                    [sys.executable, str(Path(__file__).with_name("audit.py")),
                     str(self.metadata), "--min-usable", threshold],
                    capture_output=True, text=True,
                )
                self.assertEqual(result.returncode, exit_code, result.stderr)
