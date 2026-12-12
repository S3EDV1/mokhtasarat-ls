"""Page map for the contents page and the bookmarks.

The numbers come from the paginated output itself, so they always point at the
page each part really starts on: the lecture files are paginated in
manifest.CHAPTERS order, and the section headings are located inside the
paginated sections file.
"""
import re
from pathlib import Path

import manifest

SECTIONS = '20_sections'
_HEAD = re.compile(r'<div class="h1">.*?<span>(.*?)</span>', re.S)


def build(root='paginated'):
    """Return (lecture_pages, section_pages) as PDF page numbers, in order."""
    body = 0
    lec, sec = [], []
    for name, _label in manifest.CHAPTERS:
        chunks = Path(root, name + '.html').read_text().split('<!--PAGE-->')
        if name == SECTIONS:
            for i, chunk in enumerate(chunks):
                sec.extend([manifest.START + body + i] * len(_HEAD.findall(chunk)))
        else:
            lec.append(manifest.START + body)
        body += len(chunks)
    return lec, sec
