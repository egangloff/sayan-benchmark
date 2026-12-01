import tempfile
import unittest

from pathlib import Path

from services.mangohud_parser import (
    MangoHudParser,
    MangoHudParseError,
)


class TestMangoHudParser(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.directory = Path(self.temp_dir.name)
        self.parser = MangoHudParser()
        self.path = self.directory / "benchmark.csv"

        self.path.write_text(
            "os,cpu,gpu\n"
            "Linux,Intel Core i7,NVIDIA RTX 5090\n"
            "fps,frametime,elapsed\n"
            "60,16.67,100000000\n"
            "90,11.11,200000000\n"
            "120,8.33,300000000\n",
            encoding="utf-8",
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_parse_recording(self):
        recording = self.parser.parse(self.path)

        self.assertEqual(recording.sample_count, 3)
        self.assertAlmostEqual(recording.duration, 0.3)
        self.assertAlmostEqual(
            recording.average_sampled_fps, 90.0
        )
        self.assertEqual(
            recording.metadata["gpu"], "NVIDIA RTX 5090"
        )

    def test_parse_summary(self):
        summary = self.directory / "benchmark_summary.csv"

        summary.write_text(
            "Average FPS,1% Min FPS\n"
            "90,55\n",
            encoding="utf-8",
        )

        recording = self.parser.parse(self.path)

        self.assertEqual(recording.summary["Average FPS"], 90)
        self.assertEqual(recording.summary["1% Min FPS"], 55)

    def test_missing_summary(self):
        recording = self.parser.parse(self.path)
        self.assertEqual(recording.summary, {})

    def test_missing_file(self):
        with self.assertRaises(MangoHudParseError):
            self.parser.parse(self.directory / "missing.csv")

    def test_invalid_columns(self):
        self.path.write_text(
            "os,cpu\n"
            "Linux,Intel\n"
            "invalid,elapsed\n"
            "60,100000000\n"
        )

        with self.assertRaises(MangoHudParseError):
            self.parser.parse(self.path)

    def test_invalid_timestamp_order(self):
        self.path.write_text(
            "os,cpu\n"
            "Linux,Intel\n"
            "fps,frametime,elapsed\n"
            "60,16.67,200000000\n"
            "60,16.67,100000000\n"
        )

        with self.assertRaises(MangoHudParseError):
            self.parser.parse(self.path)

    def test_invalid_numeric_value(self):
        self.path.write_text(
            "os,cpu\n"
            "Linux,Intel\n"
            "fps,frametime,elapsed\n"
            "nan,16.67,100000000\n"
        )

        with self.assertRaises(MangoHudParseError):
            self.parser.parse(self.path)


if __name__ == "__main__":
    unittest.main()
