"""Check the built site: python tools/check.py   (--online also opens the outside links). Standard library only.

Pages are up to date; links, #anchors and files exist; ids are unique; headings don't skip a level; images have alt
text; contact details aren't hard-coded in templates; site.css has no left/right rules; text colours pass WCAG AA."""
import re
import sys
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

import build

ROOT = build.ROOT
bad: list[str] = []


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.ids, self.links, self.heads, self.marks, self.issues = [], [], [], [], []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        for k in ("href", "src", "poster"):
            if a.get(k):
                self.links.append(a[k])
        if re.fullmatch("h[1-6]", tag):
            self.heads.append(int(tag[1]))
        if tag in ("header", "main", "nav", "footer"):
            self.marks.append(tag)
        if tag == "img" and "alt" not in a:
            self.issues.append(f"img without alt: {a.get('src')}")
        for ref in (a.get("aria-labelledby", "") + " " + a.get("aria-describedby", "")).split():
            self.links.append("#" + ref)


pages = {p.name: Page(p.read_text(encoding="utf-8")) for p in ROOT.glob("*.html")}
online = set()
for path, html in build.build().items():
    if not path.exists() or path.read_text(encoding="utf-8") != html:
        bad.append(f"{path.name}: out of date, run python tools/build.py")
for f in [*ROOT.glob("*.html"), *(ROOT / "assets").rglob("*.css")]:          # links are fine; nothing may load from elsewhere by itself
    text = f.read_text(encoding="utf-8")
    text = re.sub(r'<link rel="canonical"[^>]*>', "", text)
    for m in re.findall(r'''<(?:link|script|img|source|video|track|iframe)\b[^>]*?\s(?:href|src|srcset|poster)=["']?((?:https?:)?//[^"'\s>]+)|url\(["']?((?:https?:)?//[^"')]+)|@import\s+["']?((?:https?:)?//[^"']+)''', text):
        bad.append(f"{f.name}: loads something from another address: {''.join(m)}")
for name, p in pages.items():
    bad += [f"{name}: {i}" for i in p.issues]
    bad += [f"{name}: id used twice: {i}" for i in {i for i in p.ids if p.ids.count(i) > 1}]
    if p.heads.count(1) != 1:
        bad.append(f"{name}: {p.heads.count(1)} h1 headings")
    bad += [f"{name}: heading jumps from h{a} to h{b}" for a, b in zip(p.heads, p.heads[1:]) if b > a + 1]
    if name != "workshop.html" and not {"header", "main", "nav", "footer"} <= set(p.marks):
        bad.append(f"{name}: a landmark is missing")
    for link in p.links:
        if link.startswith("http"):
            online.add(link)
        elif not link.startswith(("mailto:", "data:")):
            target, _, anchor = link.partition("#")
            file = name if not target else "index.html" if target == "/" else target.lstrip("/")
            if not (ROOT / file).is_file():
                bad.append(f"{name}: missing file {link}")
            elif anchor and file in pages and anchor not in pages[file].ids:
                bad.append(f"{name}: no such anchor {link}")

cfg = build.load(ROOT / "site.config.json")
for t in (ROOT / "src").rglob("*.tmpl"):
    for word in (cfg["email"], cfg["url"].split("//")[1]):
        if word in t.read_text(encoding="utf-8"):
            bad.append(f"{t.name}: use site.config.json instead of {word}")

css = (ROOT / "assets/site.css").read_text(encoding="utf-8")
for m in re.finditer(r"(?:margin|padding|border)-(?:left|right)\b|(?<![-\w])(?:left|right):|text-align:\s*(?:left|right)", css):
    line = css[css.rfind("\n", 0, m.start()) + 1:css.find("\n", m.start())]
    if ".dev pre" not in line:                       # code always reads left to right
        bad.append(f"site.css: left/right rule breaks right-to-left: {line.strip()[:90]}")


def lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]


def ratio(a, b):
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + .05) / (lo + .05)


def tokens(block):
    return dict(re.findall(r"--([\w-]+):\s*(#[0-9A-Fa-f]{6})", block))


start = css.index(":root {")
light = tokens(css[start:css.index("}", start)])
i = css.index(':root[data-theme="dark"] {')
dark = {**light, **tokens(css[i:css.index("}", i)])}
lowest = (99, "")
for theme, t in (("light", light), ("dark", dark)):
    pairs = [(f, b, 4.5) for f in ("fg", "fg-2", "muted", "key-text", "ok", "off") for b in ("bg", "bg-2", "panel")]
    pairs += [("btn-fg", "btn", 4.5), ("btn-fg", "btn-hover", 4.5), ("key-text", "bg", 3)]   # key-text is also the focus ring
    for f, b, need in pairs:
        r = ratio(t[f], t[b])
        if need == 4.5:
            lowest = min(lowest, (r, f"{theme} {f} on {b}"))
        if r < need:
            bad.append(f"contrast {theme}: {f} on {b} is {r:.2f}, needs {need}")
print(f"{len(pages)} pages, lowest text contrast {lowest[0]:.2f}:1 ({lowest[1]})")

if "--online" in sys.argv:
    from concurrent.futures import ThreadPoolExecutor

    def get(u):
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (link check)"})
            return u, urllib.request.urlopen(req, timeout=20).status
        except Exception as e:
            return u, getattr(e, "code", type(e).__name__)
    for u, code in ThreadPoolExecutor(8).map(get, sorted(x for x in online if "fonts." not in x)):
        if code != 200:
            print(f"  outside link answered {code}: {u}")
print("\n".join(bad) if bad else "all checks passed")
sys.exit(bool(bad))
