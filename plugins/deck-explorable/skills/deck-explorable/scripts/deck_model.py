"""Load a deck folder (deck.json + pages/*.html) into a model."""
from __future__ import annotations

import html
import json
import re
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path

PAGE_ID = re.compile(r"[a-z0-9-]{1,64}")
HEADER = re.compile(r"^\s*<!--(.*?)-->", re.S)


@dataclass
class Page:
    id: str
    titre: str
    parent: str | None
    html: str
    links: list[str]
    path: Path
    declared_parent: str | None = None
    elements: int = 0
    words: int = 0
    images: list[str] = field(default_factory=list)
    styles: list[str] = field(default_factory=list)
    hrefs: list[str] = field(default_factory=list)
    attributes: list[str] = field(default_factory=list)
    has_script: bool = False
    section_id: str | None = None
    text: str = ""
    tags: list[str] = field(default_factory=list)
    safe_html: str = ""
    duplicates: list[str] = field(default_factory=list)
    tag_attrs: list[tuple[str, str, str]] = field(default_factory=list)
    declarations: int = 0


@dataclass
class Deck:
    titre: str
    theme: dict
    fil: list[str]
    sections: list[dict]
    artifact: str | None
    pages: dict[str, Page]
    folder: Path
    bad_files: list[str] = field(default_factory=list)
    symlinks: list[str] = field(default_factory=list)


ALLOWED_TAGS = {
    "section", "div", "span", "p", "h1", "h2", "h3", "h4", "h5", "h6", "ul", "ol", "li", "a", "b", "strong",
    "i", "em", "u", "s", "br", "hr", "img", "table", "thead", "tbody", "tfoot", "tr", "th", "td", "code", "pre",
    "small", "sup", "sub", "blockquote", "figure", "figcaption", "mark", "abbr", "kbd",
    "svg", "g", "path", "rect", "circle", "ellipse", "line", "polyline", "polygon", "text", "tspan", "defs",
    "lineargradient", "radialgradient", "stop", "marker", "clippath", "mask", "pattern", "symbol", "desc",
}
VOID_TAGS = {"br", "hr", "img"}
SVG_TAGS = {"svg", "g", "path", "rect", "circle", "ellipse", "line", "polyline", "polygon", "text", "tspan", "defs",
            "lineargradient", "radialgradient", "stop", "marker", "clippath", "mask", "pattern", "symbol", "desc"}
ALLOWED_ATTRS = {
    "id", "class", "style", "href", "src", "alt", "title", "data-vers", "colspan", "rowspan", "lang", "dir",
    "role", "tabindex", "width", "height", "viewbox", "xmlns", "fill", "stroke", "stroke-width", "stroke-linecap",
    "stroke-linejoin", "stroke-dasharray", "fill-opacity", "stroke-opacity", "opacity", "d", "x", "y", "x1",
    "y1", "x2", "y2", "cx", "cy", "r", "rx", "ry", "points", "transform", "offset", "stop-color",
    "stop-opacity", "font-size", "font-weight", "font-family", "text-anchor", "dominant-baseline",
    "preserveaspectratio", "gradientunits", "gradienttransform", "markerwidth", "markerheight", "refx", "refy",
    "orient", "clip-path", "marker-end", "marker-start", "fx", "fy", "spreadmethod", "patternunits", "dx", "dy",
}


def _attr_allowed(name: str) -> bool:
    return name in ALLOWED_ATTRS or name.startswith("aria-")


class _Reader(HTMLParser):
    """Reads a page once: what the check needs, and a re-serialized copy made only of allowed tokens.
    The build publishes that copy, so the browser gets exactly what the check saw."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.elements = 0
        self.links: list[str] = []
        self.images: list[str] = []
        self.styles: list[str] = []
        self.hrefs: list[str] = []
        self.attributes: list[str] = []
        self.has_script = False
        self.section_id = None
        self.heading = None
        self._in_heading = False
        self._heading_text: list[str] = []
        self.text: list[str] = []
        self.tags: list[str] = []
        self.duplicates: list[str] = []
        self.tag_attrs: list[tuple[str, str, str]] = []
        self.declarations = 0
        self.safe: list[str] = []
        self._skip = 0  # depth inside a refused element: its content is not copied

    def _open(self, tag, attrs, closed):
        self.elements += 1
        self.tags.append(tag)
        a = dict(attrs)
        self.attributes.extend(k for k, _ in attrs)
        names = [k for k, _ in attrs]
        self.duplicates.extend(sorted({k for k in names if names.count(k) > 1}))
        self.tag_attrs.extend((tag, k, v or "") for k, v in attrs)
        if tag == "script":
            self.has_script = True
        if tag == "section" and self.section_id is None:
            self.section_id = a.get("id")
        self.styles.extend(v for k, v in attrs if k == "style" and v)
        for name, value in attrs:
            if name == "href" or name.endswith(":href"):
                href = value or ""
                self.hrefs.append(href)
                if name == "href" and href.startswith("#") and len(href) > 1:
                    self.links.append(href[1:])
        if a.get("data-vers"):
            self.links.append(a["data-vers"])
        if tag == "img" and a.get("src") is not None:
            self.images.append(a["src"])
        if tag in ("h1", "h2") and self.heading is None:
            self._in_heading = True
        if self._skip or tag not in ALLOWED_TAGS:
            if not closed and tag not in VOID_TAGS:
                self._skip += 1
            return
        parts = [tag]
        for name, value in attrs:
            if _attr_allowed(name):
                parts.append(name if value is None else f'{name}="{html.escape(value, quote=True)}"')
        if closed and tag in SVG_TAGS:
            self.safe.append("<" + " ".join(parts) + "/>")
        elif closed and tag not in VOID_TAGS:
            # A browser ignores "/>" on an HTML element: close it explicitly.
            self.safe.append("<" + " ".join(parts) + f"></{tag}>")
        else:
            self.safe.append("<" + " ".join(parts) + ">")

    def handle_starttag(self, tag, attrs):
        self._open(tag, attrs, closed=False)

    def handle_startendtag(self, tag, attrs):
        self._open(tag, attrs, closed=True)

    def handle_endtag(self, tag):
        if tag in ("h1", "h2") and self._in_heading:
            self._in_heading = False
            self.heading = " ".join("".join(self._heading_text).split())
        if tag not in ALLOWED_TAGS:
            self.tags.append(tag)
            if self._skip:
                self._skip -= 1
            return
        if not self._skip and tag not in VOID_TAGS:
            self.safe.append(f"</{tag}>")

    def handle_data(self, data):
        self.text.append(data)
        if self._in_heading:
            self._heading_text.append(data)
        if not self._skip:
            self.safe.append(html.escape(data, quote=False))

    def handle_comment(self, data):
        pass  # comments never reach the published page

    def handle_decl(self, decl):
        self.declarations += 1

    def handle_pi(self, data):
        self.declarations += 1

    def unknown_decl(self, data):
        self.declarations += 1


def _header(html: str) -> dict:
    m = HEADER.match(html)
    if not m:
        return {}
    out = {}
    for part in m.group(1).split("|"):
        if ":" in part:
            k, v = part.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def _read_page(path: Path) -> Page:
    html = path.read_text(encoding="utf-8")
    head = _header(html)
    r = _Reader()
    r.feed(html)
    text = " ".join(r.text)
    return Page(
        id=path.stem, titre=head.get("titre") or r.heading or path.stem, parent=None, html=html,
        links=r.links, path=path, declared_parent=head.get("parent") or None, elements=r.elements,
        words=len(text.split()), images=r.images, styles=r.styles, hrefs=r.hrefs,
        attributes=r.attributes, has_script=r.has_script, section_id=r.section_id, text=text, tags=r.tags,
        safe_html="".join(r.safe), declarations=r.declarations, duplicates=r.duplicates, tag_attrs=r.tag_attrs)


def _resolve_parents(fil: list[str], pages: dict[str, Page]) -> None:
    """Thread pages have no parent. A detail page takes its declared parent, else the page that reaches it
    first in a breadth-first walk from the thread (thread order, then link order): the shortest path wins,
    and two details that cite each other never become each other's parent."""
    in_fil = set(fil)
    queue = [p for p in fil if p in pages]
    seen = set(queue)
    while queue:
        src = queue.pop(0)
        for target in pages[src].links:
            if target in pages and target not in seen:
                seen.add(target)
                if target not in in_fil and not pages[target].declared_parent:
                    pages[target].parent = src
                queue.append(target)
    for pid, page in pages.items():
        if pid not in in_fil and page.declared_parent:
            page.parent = page.declared_parent


def load(folder: Path) -> Deck:
    folder = Path(folder)
    meta = json.loads((folder / "deck.json").read_text(encoding="utf-8"))
    pages: dict[str, Page] = {}
    bad: list[str] = []
    pages_dir = folder / "pages"
    symlinks: list[str] = []
    if pages_dir.is_symlink():
        symlinks.append("pages")
    for path in sorted(pages_dir.glob("*.html")) if pages_dir.is_dir() and not pages_dir.is_symlink() else []:
        if path.is_symlink():
            symlinks.append(f"pages/{path.name}")
            continue
        if not PAGE_ID.fullmatch(path.stem):
            bad.append(path.name)
            continue
        pages[path.stem] = _read_page(path)
    fil = list(meta.get("fil") or [])
    _resolve_parents(fil, pages)
    return Deck(titre=meta.get("titre", ""), theme=meta.get("theme") or {}, fil=fil,
                sections=list(meta.get("sections") or []), artifact=meta.get("artifact"),
                pages=pages, folder=folder, bad_files=bad, symlinks=symlinks)
