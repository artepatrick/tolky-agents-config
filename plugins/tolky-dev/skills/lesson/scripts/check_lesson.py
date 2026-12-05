#!/usr/bin/env python3
"""Check the structure of one lesson.html of the lesson skill. Read-only: it never writes a file.

usage: python -B check_lesson.py <lesson.html>
exit 0 and "ok: <path>" when the page has every part of the lesson structure;
exit 1 and one "- <problem>" line per missing part otherwise; exit 2 on a usage error.
"""
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

ALLOWED_STYLESHEET_HOSTS = {"fonts.googleapis.com"}
PLACEHOLDER = "▸"  # the "▸" marker of template.html
VOID = {"meta", "link", "br", "img", "input", "hr", "path", "line", "rect", "circle", "polyline", "polygon", "use", "stop"}


class Lesson(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []  # (tag, id, classes)
        self.lang = ""
        self.h1 = 0
        self.map_svg = False
        self.rungs = 0
        self.key = False
        self.terms_rows = 0
        self.questions = 0
        self.summaries = 0
        self.source_links = 0
        self.next_step = False
        self.external = []
        self.text = []

    def inside(self, *, id_=None, cls=None):
        for _tag, tid, classes in self.stack:
            if id_ is not None and tid == id_:
                return True
            if cls is not None and cls in classes:
                return True
        return False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = set((a.get("class") or "").split())
        if tag == "html":
            self.lang = a.get("lang", "")
        if tag == "h1":
            self.h1 += 1
        if tag == "section" and "rung" in classes:
            self.rungs += 1
        if "key" in classes:
            self.key = True
        if tag == "svg" and self.inside(cls="map"):
            self.map_svg = True
        if tag == "tr" and self.inside(id_="termos"):
            self.terms_rows += 1
        if tag == "details" and self.inside(id_="perguntas"):
            self.questions += 1
        if tag == "summary" and self.inside(id_="perguntas"):
            self.summaries += 1
        if tag == "a" and self.inside(id_="fontes"):
            if urlparse(a.get("href", "")).scheme in ("http", "https"):
                self.source_links += 1
        if tag == "script" and a.get("src"):
            self.external.append("script " + a["src"])
        if tag == "link" and "stylesheet" in (a.get("rel") or "").split():
            host = urlparse(a.get("href", "")).hostname or ""
            if host not in ALLOWED_STYLESHEET_HOSTS:
                self.external.append("stylesheet " + a.get("href", ""))
        if tag not in VOID:
            self.stack.append((tag, a.get("id"), classes))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID and self.stack and self.stack[-1][0] == tag:
            self.stack.pop()

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        self.text.append(data)
        if self.inside(id_="fontes") and "próximo passo" in data.lower():
            self.next_step = True


def check(path):
    p = Lesson()
    p.feed(Path(path).read_text(encoding="utf-8-sig"))
    problems = []
    if not p.lang:
        problems.append('<html> has no lang attribute (use lang="pt-BR")')
    if p.h1 != 1:
        problems.append("the page needs exactly one <h1> (found %d)" % p.h1)
    if not p.map_svg:
        problems.append('no map: add <figure class="map"> with an inline <svg> under the title')
    if p.rungs < 5:
        problems.append('the ladder needs 5 <section class="rung"> (found %d)' % p.rungs)
    if not p.key:
        problems.append('no key idea box (class="key")')
    if p.terms_rows < 1:
        problems.append('no terms: add <section id="termos"> with a table row per term')
    if not 3 <= p.questions <= 5:
        problems.append('<section id="perguntas"> needs 3 to 5 <details> questions (found %d)' % p.questions)
    if p.summaries != p.questions:
        problems.append("each question <details> needs one <summary> (%d details, %d summaries)" % (p.questions, p.summaries))
    if p.source_links < 1:
        problems.append('no sources: add <section id="fontes"> with http(s) links')
    if not p.next_step:
        problems.append('mark one source as "Próximo passo" in <section id="fontes">')
    for ext in p.external:
        problems.append("external file: %s (inline it)" % ext)
    if PLACEHOLDER in "".join(p.text):
        problems.append("a template placeholder (%s) is still in the text" % PLACEHOLDER)
    return problems


def main(argv):
    if len(argv) != 2:
        print(__doc__.strip())
        return 2
    path = Path(argv[1])
    if not path.is_file():
        print("no such file: %s" % path)
        return 2
    problems = check(path)
    if problems:
        print("lesson check failed: %s" % path)
        for item in problems:
            print("- " + item)
        return 1
    print("ok: %s" % path)
    return 0


if __name__ == "__main__":
    # A Windows console or pipe can use a code page (cp1252) that cannot print every character.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv))
