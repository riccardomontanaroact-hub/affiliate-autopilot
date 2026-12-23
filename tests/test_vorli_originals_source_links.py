"""Offline checks for the Originals source links and commercial boundaries."""
import unittest
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1] / "preview" / "vorli-next"
PREFIX = "/riccardomontanaroact-hub/affiliate-autopilot/blob/"
class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.links.append(dict(attrs))

class SourceLinksTests(unittest.TestCase):
    def test_external_sources_are_distinct_and_safe(self):
        page = Links()
        page.feed((ROOT / "risorse-originali-lab.html").read_text(encoding="utf-8"))
        sources = []
        for a in page.links:
            u = urlsplit(a.get("href", ""))
            if not (u.scheme or u.netloc):
                continue
            self.assertEqual((u.scheme, u.netloc), ("https", "github.com"))
            self.assertTrue(u.path.startswith(PREFIX))
            self.assertFalse(u.query or u.fragment)
            self.assertNotIn("download", a)
            self.assertEqual(a.get("target"), "_blank")
            self.assertTrue({"noopener", "noreferrer"} <= set(a.get("rel", "").split()))
            sources.append(u.path)
        self.assertEqual(len(sources), 5)
        self.assertEqual(len(set(sources)), 5)

if __name__ == "__main__":
    unittest.main()
