import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from nul_file_gate import read_paths

SCRIPT = Path(__file__).with_name("nul_file_gate.py")
CONSUMER = "import pathlib,sys; pathlib.Path(sys.argv[1]).write_bytes(sys.stdin.buffer.read()); sys.exit(int(sys.argv[2]))"


class FileGateTests(unittest.TestCase):
    def run_gate(self, payload, status=0):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "invoked"
            proc = subprocess.run(
                [sys.executable, str(SCRIPT), "--", sys.executable, "-c", CONSUMER,
                 str(output), str(status)],
                input=payload, capture_output=True,
            )
            return proc, output.read_bytes() if output.exists() else None

    def test_empty_stream_does_not_launch(self):
        proc, output = self.run_gate(b"")
        self.assertEqual(proc.returncode, 0)
        self.assertIsNone(output)
        self.assertIn(b"skipped", proc.stderr)

    def test_space_and_newline_are_not_split(self):
        self.assertEqual(read_paths(b"some name\0line\nbreak\0"), [b"some name", b"line\nbreak"])

    def test_nonempty_bytes_reach_child_unchanged(self):
        data = b"some name\0line\nbreak\0\xc3\xa9\0"
        proc, output = self.run_gate(data)
        self.assertEqual((proc.returncode, output), (0, data))

    def test_child_status_is_preserved(self):
        proc, output = self.run_gate(b"a\0", status=7)
        self.assertEqual((proc.returncode, output), (7, b"a\0"))

    def test_blank_paths_are_invalid(self):
        for payload in (b"\0", b"\0a\0", b"a\0\0"):
            with self.subTest(payload=payload):
                proc, output = self.run_gate(payload)
                self.assertEqual(proc.returncode, 2)
                self.assertIsNone(output)

    def test_unterminated_stream_does_not_launch(self):
        proc, output = self.run_gate(b"a\0b")
        self.assertEqual(proc.returncode, 2)
        self.assertIsNone(output)

    def test_command_is_required(self):
        proc = subprocess.run([sys.executable, str(SCRIPT), "--"], capture_output=True)
        self.assertEqual(proc.returncode, 2)


if __name__ == "__main__":
    unittest.main()
