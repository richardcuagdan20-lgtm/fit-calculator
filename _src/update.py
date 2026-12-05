"""Generate the private /update/ website editor (noindex, not in public nav)."""
import json, os, glob, hashlib
from data import SITE, MODELS

GOOGLE_CLIENT_ID = "1028793506920-3arv7cdvlgglr0v9r2kcoobj1c3npofp.apps.googleusercontent.com"

FAM = [
    ("Mirage Hatchback", "mirage", "Mirage"),
    ("Mirage G4", "mirage-g4", "Mirage G4"),
    ("Xpander", "xpander", "Xpander"),
    ("Xforce", "xforce", "Xforce"),
    ("Destinator", "destinator", "Destinator"),
    ("Triton", "triton", "Triton"),
    ("Montero Sport", "montero-sport", "Montero Sport"),
    ("L300", "l300", "L300"),
    ("Versa Van", "versa-van", "Versa Van"),
    ("Outlander PHEV", "outlander-phev", "Outlander PHEV"),
]

def write(R, articles=None):
    src = os.path.dirname(os.path.abspath(__file__))
    ab = json.load(open(os.path.join(src, "optionAB_oct2026.json"), encoding="utf-8"))
    models = []
    for m in MODELS:
        models.append({
            "slug": m["slug"],
            "name": m["name"],
            "cat": m["cat"],
            "blurb": m.get("blurb") or "",
            "who": m.get("who") or "",
            "specs": [list(x) for x in (m.get("specs") or [])],
        })
    site = json.loads(json.dumps(SITE))
    site["models"] = {m["slug"]: {k: m[k] for k in ("name", "cat", "blurb", "who", "specs")} for m in models}
    payload = {
        "site": site,
        "models": models,
        "optionAB": ab,
        "families": [{"family": f, "slug": s, "name": n} for f, s, n in FAM],
    }
    # Articles tab: every published article as rendered (public content only; drafts are fetched live
    # from the repo through the publish worker after sign-in, never written into the website).
    out = os.path.join(R, "update")
    os.makedirs(out, exist_ok=True)
    arts = json.dumps({"articles": articles or []}, ensure_ascii=False, separators=(",", ":"))
    open(os.path.join(out, "articles.json"), "w", encoding="utf-8").write(arts)
    imgs = sorted(os.path.splitext(os.path.relpath(p, os.path.join(R, "assets", "img")))[0].replace(os.sep, "/")
                  for p in glob.glob(os.path.join(R, "assets", "img", "*.webp")) + glob.glob(os.path.join(R, "assets", "img", "uploads", "*.webp")))
    payload["images"] = imgs
    payload["articles_url"] = "/update/articles.json?v=" + hashlib.md5(arts.encode()).hexdigest()[:10]
    payload["bases"] = [["tips", "Tips (/tips/…)"], ["guides", "Guides (/guides/…)"], ["blog", "Blog (/blog/…)"]]
    raw = json.dumps(payload, ensure_ascii=False).replace("<", "\\u003c")
    tmpl = open(os.path.join(src, "update_page.html"), encoding="utf-8").read()
    html = tmpl.replace("__PAYLOAD__", raw).replace("__GOOGLE_CLIENT_ID__", GOOGLE_CLIENT_ID)
    out = os.path.join(R, "update")
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(html)
    robots = os.path.join(out, "robots.txt")
    open(robots, "w").write("User-agent: *\nDisallow: /\n")
