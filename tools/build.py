"""Build the site: src/ + content/ + site.config.json -> the .html files Render serves. Python standard library only.

    python tools/build.py            write the pages
    python tools/build.py --check    fail if a page is out of date (nothing is written)

In a template:  {{cfg.email}}  from site.config.json      {{t.hero.title}}  from content/<language>.json
                {{> footer}}   from src/partials/         {{current:pilot}}  marks the current page in a menu
Edit src/ and content/, never the built pages. The built pages are committed, so Render needs no build step.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TAG = re.compile(r"\{\{\s*(>\s*)?([\w.:-]+)\s*\}\}")


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def render(text: str, page: str, cfg: dict, strings: dict, depth: int = 0) -> str:
    if depth > 5:
        raise SystemExit(f"{page}: partials or strings include each other")

    def fill(m):
        partial, name = m.group(1), m.group(2)
        if partial:
            value = (ROOT / "src/partials" / f"{name}.tmpl").read_text(encoding="utf-8").rstrip("\n")
        elif name.startswith("current:"):
            return ' aria-current="page"' if name.split(":")[1] == page else ""
        else:
            kind, _, key = name.partition(".")
            value = {"cfg": cfg, "t": strings}.get(kind)
            for part in key.split("."):
                value = value.get(part) if isinstance(value, dict) else None
            if not isinstance(value, str):
                raise SystemExit(f"{page}: nothing to put in {{{{{name}}}}}")
        return render(value, page, cfg, strings, depth + 1)
    return TAG.sub(fill, text)


def build(content: Path = ROOT / "content") -> dict[Path, str]:
    """{output path: html}. English pages go to the root. Another language gets only the home page, at /<lang>/, and
    only once its file says "reviewed": true (a native speaker has checked it)."""
    cfg = load(ROOT / "site.config.json")
    cfg = {**cfg, "url": cfg["url"].rstrip("/"), "host": cfg["url"].split("//")[1].strip("/")}
    out = {}
    en = load(content / "en.json")
    for tmpl in sorted((ROOT / "src/pages").glob("*.tmpl")):
        page = tmpl.stem
        path = "" if page == "index" else f"{page}.html"
        out[ROOT / f"{page}.html"] = render(tmpl.read_text(encoding="utf-8"), page, {**cfg, "path": path}, en)
    for f in sorted(content.glob("*.json")):
        strings = load(f)
        if f.stem != "en" and strings["meta"].get("reviewed") is True:
            html = render((ROOT / "src/pages/index.tmpl").read_text(encoding="utf-8"), "index",
                          {**cfg, "path": f"{f.stem}/"}, strings)
            out[ROOT / f.stem / "index.html"] = html
    return out


def main() -> None:
    stale = []
    for path, html in build().items():
        old = path.read_text(encoding="utf-8") if path.exists() else None
        if old != html:
            stale.append(str(path.relative_to(ROOT)))
            if "--check" not in sys.argv:
                path.parent.mkdir(exist_ok=True)
                path.write_text(html, encoding="utf-8", newline="\n")
    if "--check" in sys.argv and stale:
        raise SystemExit(f"out of date, run python tools/build.py: {', '.join(stale)}")
    print(("up to date" if not stale else "wrote " + ", ".join(stale)))


if __name__ == "__main__":
    main()
