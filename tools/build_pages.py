"""Rebuild the static GitHub Pages reader: python3 -m pip install markdown-it-py"""
from pathlib import Path
import re

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]
source = (ROOT / "README.md").read_text()
md = MarkdownIt("commonmark", {"html": True}).enable("table")
body = md.render(source)
chapters = re.findall(r'<p><a id="([a-z]+)"></a></p>\s*<h2>(.*?)</h2>', body)
assert len(chapters) == 16, "Check reader navigation against the handbook"
links = "".join(f'<a href="#{anchor}">{title}</a>' for anchor, title in chapters)
body = re.sub(r'<p><a id="([a-z]+)"></a></p>\s*<h2>', r'<h2 id="\1">', body)
body = re.sub(r'<li>\[ \] ', '<li class="task">', body)
body = body.replace("<table>", '<div class="scroll"><table>').replace("</table>", "</table></div>")
page = """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Networking Handbook | Tarmoq qo'llanmasi</title>
<link rel="stylesheet" href="reader.css">
<a class="skip" href="#book">Read / O'qish</a>
<header><a href="#book">Networking Handbook</a><a href="https://github.com/akarshiev/networking-handbook">GitHub</a></header>
<div class="layout"><aside><nav aria-label="Chapters"><b>Contents / Mundarija</b>""" + links + """</nav></aside>
<main id="book">""" + body + """</main></div></html>
"""
(ROOT / "index.html").write_text(page)
