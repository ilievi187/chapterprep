from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / "chapterprep.py"


class ChapterPrepTests(unittest.TestCase):
    def run_cli(self, text, *args):
        return subprocess.run([sys.executable, str(CLI), "-", *args], input=text.encode("utf-8"),
                              capture_output=True, check=False)

    def test_normalizes_and_preserves_cyrillic_comments_bom_and_crlf(self):
        r = self.run_cli("\ufeff# Demo\r\n0:00 Начало\r\n0:10 Тест\r\n0:20 Край\r\n", "--duration", "0:30")
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout.decode(), "00:00 Начало\n00:10 Тест\n00:20 Край\n")

    def test_reports_first_count_minimum_and_duplicate(self):
        r = self.run_cli("0:01 First\n0:09 Too close\n0:09 Duplicate\n", "--duration", "1:00")
        self.assertEqual(r.returncode, 1)
        for expected in [b"first timestamp", b"shorter than 10", b"strictly increase"]:
            self.assertIn(expected, r.stderr)
        self.assertEqual(r.stdout, b"")
        self.assertIn(b"at least three", self.run_cli("0:00 One\n").stderr)

    def test_checks_last_duration_and_terminal_timestamp(self):
        chapters = "0:00 One\n0:10 Two\n0:20 Three\n"
        self.assertIn(b"last chapter", self.run_cli(chapters, "--duration", "0:29").stderr)
        self.assertIn(b"at or beyond", self.run_cli(chapters, "--duration", "0:20").stderr)

    def test_hour_presentation_and_check_only(self):
        chapters = "0:00 One\n59:47 Two\n1:00:00 Three"
        r = self.run_cli(chapters, "--duration", "1:00:10")
        self.assertEqual(r.stdout, b"00:00:00 One\n00:59:47 Two\n01:00:00 Three\n")
        r = self.run_cli(chapters, "--check")
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout, b"")
        self.assertIn(b"not checked", r.stderr)

    def test_malformed_lines_and_invalid_duration(self):
        r = self.run_cli("0:99 Wrong\n0:10\n0:20 Valid")
        self.assertEqual(r.returncode, 1)
        self.assertIn(b"line 1:", r.stderr)
        self.assertIn(b"line 2:", r.stderr)
        self.assertEqual(self.run_cli("", "--duration", "0:00").returncode, 2)

    def test_missing_and_invalid_file(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "missing.txt"
            cmd = [sys.executable, str(CLI), str(path)]
            self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 2)
            path.write_bytes(b"\xff")
            self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 2)
