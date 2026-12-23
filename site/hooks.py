"""MkDocs hooks: links that leave docs/ go to GitHub, and the first run's photos come from evidence/."""

import posixpath
import re
from pathlib import Path

from mkdocs.structure.files import File

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r"(?<=\]\()(?!\w+:|#|/)([^)\s]+)(?=\))")


def on_page_markdown(markdown, page, config, files):
    folder = posixpath.dirname(page.file.src_uri)

    def outside(link):
        path = posixpath.normpath(posixpath.join(folder, link[1]))
        if not path.startswith("../"):
            return link[1]
        path = path[3:]
        if not (ROOT / path.partition("#")[0]).exists():
            raise FileNotFoundError(f"{page.file.src_uri} links to {link[1]}, which isn't in the repository")
        return f"{config.repo_url}/blob/main/{path}"

    return LINK.sub(outside, markdown)


def on_page_content(html, page, config, files):
    """Mark drawings, which need a font that has box-drawing characters: ours doesn't."""
    return re.sub(r'<div class="codehilite">(?=(?:(?!</div>).)*[─│])', '<div class="codehilite drawing">', html, flags=re.S)


def on_files(files, config):
    for still in sorted((ROOT / "evidence/2026-12-23-first-run/stills").glob("*.jpg")):
        files.append(File.generated(config, f"assets/first-run/{still.name}", abs_src_path=str(still)))
    return files
