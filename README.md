# Shanidar website

The public site for [Shanidar](https://github.com/peshawa65/shanidar), an open-source prototype that turns a lab's own
computers into a shared AI service. Plain HTML, CSS and a little JavaScript, hosted on Render as a static site.
Pushing to `main` publishes it.

## Changing something

| To change | Edit |
| --- | --- |
| The site address, contact email or GitHub links | `site.config.json` (one place) |
| The home page's words, and the header and footer | `content/en.json` |
| The home page's layout | `src/pages/index.tmpl` |
| The other pages | `src/pages/*.tmpl` |
| Header, footer, icons, `<head>` | `src/partials/` |
| Styles, script | `assets/site.css`, `assets/site.js` |

Then build and check (Python 3, nothing to install), and commit the built `.html` files too, because Render serves them as
they are:

```
python tools/build.py
python tools/check.py            # add --online to test outside links
python -m http.server 8080       # preview at http://127.0.0.1:8080
```

A new address also has to be set as a custom domain in Render.

## Other languages

The site is **English only**. Please don't add machine-translated text. When a native speaker has written or reviewed
a translation of the home page:

1. Copy `content/en.json` to `content/<language code>.json` and translate the values.
   Keep the keys, the HTML tags and names such as `lab-pc-1`.
2. In its `meta` block set `"lang"` to the same code, and `"dir": "rtl"` if the language is written from right to left. Keep `"reviewed": false` while working.
3. After the review, set `"reviewed": true` and build. The page appears at `/<language code>/`.
4. Add links between the languages, `hreflang` tags, and translated captions for the video.

The styles use logical properties (`margin-inline`, `inset-inline`, `text-align: start`), so the layout flips by itself.
The other pages (pilot, contribute, about) are English in their templates; move their text to `content/` when needed.

The demo's pictures and English captions are in `assets/demo/`. The captions come from the narration script; their
timing within each scene is estimated.

Licensed under Apache-2.0.
