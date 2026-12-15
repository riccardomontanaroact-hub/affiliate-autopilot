"""Offline regression checks for VORLI Originals. Run: python -m unittest discover -s tests -p test_vorli_originals.py"""
import csv
import unittest
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parents[1] / "preview" / "vorli-next"
LIB = "risorse-originali-lab.html"
EXPECTED = {"scheda-confronto-tech-lab.csv", "guida-scelta-tech-lab.html",
            "glossario-tech-lab.html", "matrice-scelta-tech-lab.html"}

class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = []
        self.feed(path.read_text(encoding="utf-8"))
    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

class OriginalsTests(unittest.TestCase):
    def test_local_links_and_fragments(self):
        for name in (LIB, "catalogo-lab.html"):
            page = Page(ROOT / name)
            for tag, attrs in page.tags:
                for key in ("href", "src"):
                    if key not in attrs:
                        continue
                    url = urlsplit(attrs[key])
                    if url.scheme or url.netloc:
                        continue
                    target = (ROOT / unquote(url.path)) if url.path else ROOT / name
                    with self.subTest(page=name, link=attrs[key]):
                        self.assertTrue(target.is_file(), str(target))
                        if url.fragment:
                            self.assertIn(unquote(url.fragment), [a.get("id") for _, a in Page(target).tags])

    def test_library_downloads_and_preview(self):
        page = Page(ROOT / LIB)
        links = [a for t, a in page.tags if t == "a"]
        self.assertTrue(EXPECTED <= {a.get("href") for a in links})
        self.assertTrue(any(a.get("href") == "scheda-confronto-tech-lab.csv" and "download" in a for a in links))
        self.assertTrue(any(t == "meta" and a.get("name") == "robots" and "noindex" in a.get("content", "") for t,a in page.tags))
        self.assertFalse(any(t in {"form", "iframe", "script"} for t,a in page.tags))
        for a in links:
            url = urlsplit(a.get("href", ""))
            if url.scheme or url.netloc:
                self.assertEqual(url.scheme, "https")
                self.assertEqual(url.netloc, "github.com")
                self.assertTrue(url.path.startswith("/riccardomontanaroact-hub/affiliate-autopilot/blob/"))

    def test_csv_structure(self):
        with (ROOT / "scheda-confronto-tech-lab.csv").open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.reader(f))
        self.assertEqual(len(rows), 25)
        self.assertEqual(len({row[0] for row in rows[1:]}), 8)
        self.assertTrue(all(len(row) == 6 for row in rows))
        self.assertTrue(all(row[1].strip() and not any(row[2:]) for row in rows[1:]))

if __name__ == "__main__":
    unittest.main()
