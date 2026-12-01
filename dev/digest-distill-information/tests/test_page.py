import importlib.util
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[3] / "plugins/yili-skills/skills/digest-distill-information/scripts"
spec = importlib.util.spec_from_file_location("page", SCRIPTS / "page.py")
page = importlib.util.module_from_spec(spec)
spec.loader.exec_module(page)


class KindTests(unittest.TestCase):
    def test_kinds(self):
        self.assertEqual(page.kind_of("https://x/c.vtt?sig=1", "application/octet-stream"), "caption")
        self.assertEqual(page.kind_of("https://x/sub", "text/vtt; charset=utf-8"), "caption")
        self.assertEqual(page.kind_of("https://cdn/v/abc", "video/mp4"), "media")
        self.assertEqual(page.kind_of("https://cdn/a.m4a", ""), "media")
        self.assertEqual(page.kind_of("https://x/api/detail", "application/json"), "data")
        self.assertIsNone(page.kind_of("https://x/app.js", "application/javascript"))


class MediaTests(unittest.TestCase):
    def test_range_parameters_are_dropped(self):
        self.assertEqual(page.without_range("https://cdn/v.mp4?a=1&range=0-1000&bytestart=0"), "https://cdn/v.mp4?a=1")

    def test_total_size_prefers_content_range(self):
        self.assertEqual(page.total_size({"content-range": "bytes 0-999/52000", "content-length": "1000"}), 52000)
        self.assertEqual(page.total_size({"content-length": "1000"}), 1000)

    def test_audio_before_video_then_whole_files_then_size(self):
        seen = {"https://cdn/v.mp4": ("video/mp4", 9_000_000), "https://cdn/a.m4a": ("audio/mp4", 2_000_000)}
        self.assertEqual(page.choose_media(seen), "https://cdn/a.m4a")
        seen = {"https://cdn/seg1.m4s": ("video/mp4", 9_000_000), "https://cdn/v.mp4": ("video/mp4", 5_000_000)}
        self.assertEqual(page.choose_media(seen), "https://cdn/v.mp4")
        self.assertIsNone(page.choose_media({}))


class EncodingTests(unittest.TestCase):
    def test_double_encoded_text_is_repaired(self):
        text = "第一句话 café"
        as_browser_reads_it = "".join(bytes([b]).decode("cp1252", errors="ignore") or chr(b)
                                      for b in text.encode("utf-8"))
        self.assertEqual(page.undo_double_encoding(as_browser_reads_it.encode("utf-8")), text.encode("utf-8"))

    def test_correct_text_is_unchanged(self):
        for text in ("第一句话", "café", "plain"):
            self.assertEqual(page.undo_double_encoding(text.encode("utf-8")), text.encode("utf-8"))


class EmbeddedTests(unittest.TestCase):
    def test_plain_and_percent_encoded_json(self):
        self.assertEqual(page.embedded_json('{"a": 1}'), {"a": 1})
        self.assertEqual(page.embedded_json("%7B%22a%22%3A%22%E8%82%A1%22%7D"), {"a": "股"})
        self.assertIsNone(page.embedded_json("window.x = 1"))


if __name__ == "__main__":
    unittest.main()
