"""Article store for the /update/ editor (Articles tab).

Files (committed by the publish worker after Google sign-in + publish key):
  _src/articles/<base>--<slug>.json          published: rendered on the site
  _src/articles/drafts/<base>--<slug>.json   drafts: NEVER rendered, never listed, never in the sitemap

Two kinds:
  kind="new"       a new article written in the editor. Rendered with the normal article template.
  kind="override"  edits to an existing (Python-generated) article. Only the fields present replace the
                   generated ones (title, seo, desc, img, alt, body). Delete the file to revert.

Every body is sanitized here at build time (allowlist), so nothing in the store can inject script.
A bad file is skipped with a warning; it never breaks the build.
"""
import glob, json, os, re, html
from html.parser import HTMLParser

SRC = os.path.dirname(os.path.abspath(__file__))
STORE = os.path.join(SRC, "articles")
BASES = ("tips", "guides", "blog")
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
IMGKEY_RE = re.compile(r"^(?:uploads/)?[a-z0-9][a-z0-9_-]{0,80}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# ---------- HTML sanitizer (same rules as the editor's client-side sanitizer) ----------
ALLOWED = {"p", "h2", "h3", "h4", "ul", "ol", "li", "b", "strong", "i", "em", "u", "s", "a", "img", "figure",
           "figcaption", "table", "thead", "tbody", "tfoot", "tr", "th", "td", "caption", "br", "hr",
           "blockquote", "div", "span", "code", "small", "sup", "sub"}
VOID = {"br", "hr", "img"}
DROP_WITH_CONTENT = {"script", "style", "template", "noscript", "iframe", "object", "embed", "svg", "math",
                     "textarea", "select", "head", "title", "frameset", "frame", "applet"}
RENAME = {"h1": "h2", "h5": "h4", "h6": "h4"}
ATTRS = {"a": {"href", "target", "rel"}, "img": {"src", "alt", "width", "height", "loading"},
         "th": {"colspan", "rowspan", "scope"}, "td": {"colspan", "rowspan"}, "ol": {"start"}}
CLASS_RE = re.compile(r"^[A-Za-z0-9 _-]{1,80}$")
HREF_RE = re.compile(r"^(?:/(?!/)|#|https?://|mailto:|tel:)", re.I)
IMG_SRC_RE = re.compile(r"^/assets/img/(?!.*\.\.)[A-Za-z0-9_/.-]+\.(?:webp|jpe?g|png)$")
NUM_RE = re.compile(r"^\d{1,4}$")
# inert tracking hooks the site's own JS reads on CTA links (Messenger / Inquire this promo / Pre-qualify)
A_DATA = {"data-track", "data-msgr", "data-place", "data-inquire", "data-variant", "data-model", "data-cta"}
DATA_VAL_RE = re.compile(r"^[A-Za-z0-9 _.:/-]{0,80}$")

class _San(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []; self.stack = []; self.drop = 0
    def _attrs(self, tag, attrs):
        keep = []
        allowed = ATTRS.get(tag, set())
        d = {}
        for k, v in attrs:
            k = (k or "").lower(); v = "" if v is None else str(v).strip()
            if k in d: continue
            d[k] = v
        for k, v in d.items():
            if k == "class":
                if CLASS_RE.match(v): keep.append((k, v))
            elif tag == "a" and k in A_DATA:
                if DATA_VAL_RE.match(v): keep.append((k, v))
            elif k in allowed:
                if k == "href":
                    if not HREF_RE.match(v) or re.search(r"[\x00-\x1f]", v): continue
                elif k == "src":
                    if not IMG_SRC_RE.match(v): return None  # drop the whole <img>
                elif k == "target":
                    if v != "_blank": continue
                elif k == "rel":
                    v = " ".join(x for x in v.split() if x in ("noopener", "noreferrer", "nofollow", "sponsored"))
                    if not v: continue
                elif k in ("width", "height", "colspan", "rowspan", "start"):
                    if not NUM_RE.match(v): continue
                elif k == "loading":
                    if v not in ("lazy", "eager"): continue
                elif k == "scope":
                    if v not in ("row", "col"): continue
                keep.append((k, v))
        if tag == "img" and "src" not in d: return None
        if tag == "img" and not any(k == "loading" for k, _ in keep): keep.append(("loading", "lazy"))
        if tag == "a" and any(k == "target" for k, _ in keep) and not any(k == "rel" for k, _ in keep):
            keep.append(("rel", "noopener"))
        return keep
    def handle_starttag(self, tag, attrs, selfclose=False):
        tag = RENAME.get(tag.lower(), tag.lower())
        if self.drop:
            if tag in DROP_WITH_CONTENT: self.drop += 1
            return
        if tag in DROP_WITH_CONTENT:
            self.drop = 1; return
        if tag not in ALLOWED: return
        a = self._attrs(tag, attrs)
        if a is None: return
        self.out.append("<" + tag + "".join(f' {k}="{html.escape(v, quote=True)}"' for k, v in a) + ">")
        if tag not in VOID: self.stack.append(tag)
    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs, True)
        t = RENAME.get(tag.lower(), tag.lower())
        if t not in VOID and self.stack and self.stack[-1] == t and not self.drop:
            self.out.append("</" + self.stack.pop() + ">")
    def handle_endtag(self, tag):
        tag = RENAME.get(tag.lower(), tag.lower())
        if self.drop:
            if tag in DROP_WITH_CONTENT: self.drop -= 1
            return
        if tag not in ALLOWED or tag in VOID or tag not in self.stack: return
        while self.stack:
            t = self.stack.pop(); self.out.append("</" + t + ">")
            if t == tag: break
    def handle_data(self, data):
        if not self.drop: self.out.append(html.escape(data, quote=False))
    def close(self):
        super().close()
        while self.stack: self.out.append("</" + self.stack.pop() + ">")
        return "".join(self.out)

def sanitize(body):
    p = _San(); p.feed(str(body or "")); return p.close().strip()

# Generated bodies with interactive widgets (calculators, scripts, data-* hooks) cannot be edited safely.
LOCK_RE = re.compile(r"<(?:script|form|iframe|svg|style|button|input|select|textarea|video|audio|source|picture|details|summary|canvas)\b|\sdata-(?!(?:track|msgr|place|inquire|variant|model|cta)=)[\w-]+|\son\w+\s*=", re.I)
def body_lock_reason(body):
    m = LOCK_RE.search(body or "")
    return "This article has a built-in calculator, widget or script, so its body can't be edited here (title, description and header image still can)." if m else ""

# ---------- store loading ----------
def _warn(msg): print("[articles] WARNING:", msg)

def _clean(d, path):
    if not isinstance(d, dict): raise ValueError("not an object")
    kind = d.get("kind")
    base = d.get("base"); slug = d.get("slug")
    if kind not in ("new", "override"): raise ValueError("kind must be new or override")
    if base not in BASES: raise ValueError("bad base")
    if not isinstance(slug, str) or not SLUG_RE.match(slug) or len(slug) > 90: raise ValueError("bad slug")
    if os.path.basename(path) != f"{base}--{slug}.json": raise ValueError("file name must be <base>--<slug>.json")
    out = {"kind": kind, "base": base, "slug": slug}
    for k, lim in (("title", 160), ("seo", 160), ("desc", 400), ("alt", 220)):
        if d.get(k) is not None:
            v = re.sub(r"\s+", " ", str(d[k])).strip()[:lim]
            if v: out[k] = v
    if d.get("img"):
        if not IMGKEY_RE.match(str(d["img"])): raise ValueError("bad img")
        out["img"] = str(d["img"])
    if d.get("body") is not None:
        out["body"] = sanitize(d["body"])
    for k in ("date", "updated"):
        if d.get(k):
            if not DATE_RE.match(str(d[k])): raise ValueError("bad " + k)
            out[k] = str(d[k])
    if kind == "new":
        for k in ("title", "desc", "body", "img", "date"):
            if not out.get(k): raise ValueError("new article needs " + k)
        out.setdefault("alt", out["title"])
    return out

def load(folder=None):
    """Return published store entries (drafts are ignored)."""
    folder = folder or STORE
    res = []
    for p in sorted(glob.glob(os.path.join(folder, "*.json"))):
        try:
            res.append(_clean(json.load(open(p, encoding="utf-8")), p))
        except Exception as err:
            _warn(f"skipped {os.path.relpath(p, SRC)}: {err}")
    return res

def apply(lists, taken_urls, folder=None):
    """lists = {"guides": GUIDES, "tips": TIPS, "blog": POSTS} (mutated in place).
    taken_urls = every URL path already generated (new articles can't reuse one)."""
    store = load(folder)
    applied = {"override": [], "new": [], "new_urls": []}
    for s in store:
        items = lists[s["base"]]
        if s["kind"] == "override":
            a = next((x for x in items if x["slug"] == s["slug"]), None)
            if a is None:
                _warn(f"override for /{s['base']}/{s['slug']}/ has no matching article; skipped"); continue
            if "body" in s and body_lock_reason(a.get("body", "")):
                _warn(f"/{s['base']}/{s['slug']}/ body is locked (widget); body override ignored"); s.pop("body")
            for k in ("title", "seo", "desc", "img", "alt", "body"):
                if k in s: a[k] = s[k]
            if "body" in s: a["_ovbody"] = True
            if s.get("updated"): a["updated"] = s["updated"]
            a["_store"] = "override"
            applied["override"].append(s["slug"])
        else:
            url = f"/{s['base']}/{s['slug']}/"
            if url in taken_urls or any(x["slug"] == s["slug"] for x in items):
                _warn(f"new article {url} uses a URL that already exists; skipped"); continue
            a = {"slug": s["slug"], "date": s["date"], "img": s["img"], "alt": s.get("alt") or s["title"],
                 "title": s["title"], "desc": s["desc"], "body": MARK + s["body"], "_store": "new", "_ovbody": True,
                 "by": "Mitsubishi Sales Executive"}
            if s.get("seo"): a["seo"] = s["seo"]
            if s.get("updated"): a["updated"] = s["updated"]
            items.insert(0, a)
            taken_urls.add(url)
            applied["new"].append(s["slug"]); applied["new_urls"].append((s["base"], s["slug"]))
    return applied

# Pages built from kind="new" files carry this marker, so an unpublished article's old page folder is removed
# on the next build (GitHub Pages would otherwise keep serving the stale file).
MARK = "<!--editor-article-->"
def remove_unpublished(R, applied):
    live = {(b, s) for b, s in applied.get("new_urls", [])}
    gone = []
    for base in BASES:
        for f in glob.glob(os.path.join(R, base, "*", "index.html")):
            slug = os.path.basename(os.path.dirname(f))
            if (base, slug) in live: continue
            try:
                if MARK in open(f, encoding="utf-8").read():
                    os.remove(f)
                    try: os.rmdir(os.path.dirname(f))
                    except OSError: pass
                    gone.append(f"/{base}/{slug}/")
            except OSError: pass
    for g in gone: print("[articles] removed unpublished page", g)
    return gone

# ---------- uploaded photos: assets/img/uploads/<stem>.(jpg|png) -> <stem>.webp (max 1600 px wide) ----------
def process_uploads(R):
    up = os.path.join(R, "assets", "img", "uploads")
    if not os.path.isdir(up): return 0
    try:
        from PIL import Image, ImageOps
    except Exception:
        _warn("Pillow missing; uploaded photos not converted"); return 0
    n = 0
    for p in sorted(glob.glob(os.path.join(up, "*"))):
        stem, ext = os.path.splitext(os.path.basename(p)); ext = ext.lower()
        if ext not in (".jpg", ".jpeg", ".png"): continue
        dst = os.path.join(up, stem + ".webp")
        if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(p): continue
        try:
            im = ImageOps.exif_transpose(Image.open(p))
            im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
            if im.width > 1600: im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
            im.save(dst, "WEBP", quality=82, method=6); n += 1
        except Exception as err:
            _warn(f"could not convert {os.path.basename(p)}: {err}")
    return n
