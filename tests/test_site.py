"""The built site: every link and file inside it exists, and it loads nothing from elsewhere. Needs `mkdocs build` first."""

import re
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

SITE = Path(__file__).resolve().parent.parent / "out/site"
HOME = "https://abdelstark.github.io/ZkDuck/"


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids, self.links, self.loads, self.no_alt = set(), [], [], []
        self.feed(path.read_text())

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.ids.add(a.get("id"))
        if tag == "a" and "href" in a:
            self.links.append(a["href"])
        if tag in ("img", "script") and "src" in a or tag == "link" and a.get("rel") != "canonical":
            self.loads.append(a.get("src") or a["href"])
        if tag == "img" and "alt" not in a:
            self.no_alt.append(a["src"])


class Site(unittest.TestCase):
    def test_links_and_files(self):
        pages = {path: Page(path) for path in SITE.rglob("*.html")}
        self.assertGreater(len(pages), 10)
        for path, page in pages.items():
            here = HOME + path.relative_to(SITE).as_posix().removesuffix("index.html")
            self.assertEqual(page.no_alt, [], here)
            for link in page.links + page.loads:
                url = urljoin(here, link)
                if not url.startswith(HOME):
                    self.assertNotIn(link, page.loads, f"{here} loads {link} from elsewhere")
                    continue
                target = SITE / unquote(urlsplit(url).path.removeprefix("/ZkDuck/"))
                target = target / "index.html" if target.is_dir() else target
                self.assertTrue(target.is_file(), f"{here}: {link}")
                if (anchor := unquote(urlsplit(url).fragment)) and target in pages:
                    self.assertIn(anchor, pages[target].ids, f"{here}: {link}")

    def test_the_demo_replays_the_real_log(self):
        log = (SITE.parent.parent / "evidence/2026-12-23-first-run/run.log").read_text()
        script = (SITE / "js/site.js").read_text()
        replayed = [line for text in re.findall(r"log: `(.*?)`", script, re.S) for line in text.splitlines()]
        self.assertEqual(len(replayed), 4)
        for line in replayed:
            self.assertIn(f" {line}\n", log)


if __name__ == "__main__":
    unittest.main()
