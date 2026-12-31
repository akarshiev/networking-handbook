"""Build both GitHub Pages editions from README.md with markdown-it-py."""
import re
from pathlib import Path

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]
MD = MarkdownIt("commonmark", {"html": True}).enable("table")
LANGUAGES = ("uz", "en")
# These slashes join protocol names rather than translations.
PROTOCOL_PAIRS = {"A / AAAA", "TXT / PTR", "NS / SOA", "Accept-Encoding / Content-Encoding"}


def translation(text, lang):
    if " / " not in text or text in PROTOCOL_PAIRS:
        return text
    en, uz = text.split(" / ", 1)
    return uz if lang == "uz" else en


def localize(source, lang):
    """Select paired paragraphs and table columns before rendering Markdown."""
    lines = []
    in_code = parallel_table = False
    for line in source.splitlines():
        if line.startswith("```"):
            in_code = not in_code
        elif in_code:
            # Commands and sample output stay intact. Only paired comments vary.
            if line.startswith("# ") and " / " in line:
                prefix, sep, label = line[2:].partition(": ")
                if not sep:
                    prefix, label = "", prefix
                line = "# " + prefix + sep + translation(label, lang)
        elif line.startswith(("**EN** ", "**UZ** ")):
            marker, paragraph = line.split(" ", 1)
            if marker != f"**{lang.upper()}**":
                continue
            line = paragraph
        elif line.startswith("|"):
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            if cells[-2:] == ["English", "O'zbekcha"]:
                parallel_table = True
                cells = [translation(cells[0], lang), "Izoh" if lang == "uz" else "Explanation"]
            elif parallel_table:
                cells = [translation(cells[0], lang), cells[2 if lang == "uz" else 1]]
            else:
                cells = [translation(cell, lang) for cell in cells]
            line = "| " + " | ".join(cells) + " |"
        else:
            parallel_table = False
            if line.startswith("#"):
                prefix, title = re.match(r"^(#+ (?:\d+\. )?)(.*)$", line).groups()
                line = prefix + translation(title, lang)
            elif line.startswith("- [ ] "):
                text = line[6:]
                activity = translation(text, lang)
                # The chapter range at the end of the paired label serves both editions.
                sections = re.search(r" \(\d+-\d+\)\.$", text)
                if sections and lang == "en":
                    activity += sections[0]
                line = "- " + activity
            elif "[" in line and "](" in line:
                line = re.sub(r"\[([^\]]+)\]\(", lambda m: "[" + translation(m[1], lang) + "](", line)
                if line.startswith("- ") and " / " in line:
                    label, sep, citation = line[2:].partition(": [")
                    line = "- " + translation(label, lang) + sep + citation
            elif line.startswith("- "):
                line = "- " + translation(line[2:], lang)
        lines.append(line)
    return "\n".join(lines)


def build(source, lang):
    uz = lang == "uz"
    body = MD.render(localize(source, lang))
    body = re.sub(r'<p><a id="([a-z]+)"></a></p>\s*<h2>', r'<h2 id="\1">', body)
    chapters = re.findall(r'<h2 id="([a-z]+)">(.*?)</h2>', body)
    assert len(chapters) == 16
    links = "".join(f'<a href="#{anchor}">{title}</a>' for anchor, title in chapters)
    body = body.replace("<table>", '<div class="scroll"><table>').replace("</table>", "</table></div>")
    contents = "Mundarija" if uz else "Contents"
    title = "Tarmoq qo'llanmasi" if uz else "Networking Handbook"
    skip = "Matnga o'tish" if uz else "Skip to content"
    switches = "".join(
        f'<a href="{filename}" lang="{code}" hreflang="{code}" '
        + ('aria-current="page" ' if code == lang else '')
        + f'aria-label="{label}">{code.upper()}</a>'
        for code, filename, label in (("uz", "index.html", "O'zbekcha"), ("en", "en.html", "English"))
    )
    return f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><link rel="stylesheet" href="reader.css"><script src="reader.js" defer></script></head>
<body><a class="skip" href="#book">{skip}</a>
<header><a href="#book">{title}</a><div class="controls"><nav class="languages" aria-label="{'Til' if uz else 'Language'}">{switches}</nav>
<a href="https://github.com/akarshiev/networking-handbook">GitHub</a></div></header>
<div class="layout"><aside><nav aria-label="{contents}"><b>{contents}</b>{links}</nav></aside>
<main id="book">{body}</main></div></body></html>
"""


source = (ROOT / "README.md").read_text()
for lang in LANGUAGES:
    target = "index.html" if lang == "uz" else "en.html"
    (ROOT / target).write_text(build(source, lang))
