/**
 * Private publish API for the website editor.
 * Secrets (set in the Cloudflare dashboard, never in this file):
 *   PUBLISH_KEY — private key Richard enters on the Update page
 *   GITHUB_PAT — fine-grained token with Contents: Read and write on fit-calculator
 *   GOOGLE_CLIENT_ID — OAuth web client ID for Sign in with Google
 * Auth: valid Google ID token (or Cloudflare Access email) for
 * richard.cuagdan20@gmail.com, AND X-Publish-Key matching PUBLISH_KEY.
 *
 * Routes (the Cloudflare route is www.mitsubishi-sjdm.com/api/site-update*):
 *   POST /api/site-update        publish editor changes (unchanged)
 *   POST /api/site-update/guide  return the private "Access guide" (same auth)
 *   POST /api/site-update/articles/drafts  list draft articles (live from the repo)
 *   POST /api/site-update/articles/get     read one article file from the repo
 *   POST /api/site-update/articles/save    {action: draft|publish|discard|unpublish, article, images}
 *        commits _src/articles/(drafts/)<base>--<slug>.json (+ photos in assets/img/uploads/)
 *        to main in ONE commit; the "Rebuild site" GitHub Action then rebuilds the pages.
 *        Drafts live in _src/articles/drafts/ and are never rendered on the website.
 *   Every route above sits behind the same Google sign-in + publish key check.
 *
 * The Access guide text is NEVER stored in this public repo. The deploy step
 * (kept outside the repo) swaps the ACCESS_GUIDE placeholder below for the
 * private JSON at upload time. In the repo it stays null, so the guide route
 * answers 404 until the private build is deployed.
 */
const ALLOWED_EMAILS = ["richard.cuagdan20@gmail.com"];
const ALLOWED_ORIGINS = new Set([
  "https://www.mitsubishi-sjdm.com",
  "https://mitsubishi-sjdm.com",
]);
const REPO = "richardcuagdan20-lgtm/fit-calculator";
const ACCESS_GUIDE = /*__ACCESS_GUIDE__*/ null;

function corsHeaders(origin) {
  const allow = ALLOWED_ORIGINS.has(origin) ? origin : "https://www.mitsubishi-sjdm.com";
  return {
    "Access-Control-Allow-Origin": allow,
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, X-Publish-Key, X-Google-Token",
    "Access-Control-Allow-Credentials": "true",
    "Vary": "Origin",
  };
}

function json(status, body, origin) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { ...corsHeaders(origin), "Content-Type": "application/json", "Cache-Control": "no-store" },
  });
}

function timingSafeEqual(a, b) {
  const enc = new TextEncoder();
  const aa = enc.encode(String(a));
  const bb = enc.encode(String(b));
  const len = Math.max(aa.length, bb.length);
  let out = aa.length === bb.length ? 0 : 1;
  for (let i = 0; i < len; i++) {
    out |= (aa[i] || 0) ^ (bb[i] || 0);
  }
  return out === 0;
}

async function verifyGoogleJwt(token, env) {
  const expectedAud = (env.GOOGLE_CLIENT_ID || "").trim();
  if (!token || !expectedAud) return false;
  const r = await fetch("https://oauth2.googleapis.com/tokeninfo?id_token=" + encodeURIComponent(token));
  if (!r.ok) return false;
  const t = await r.json();
  if (String(t.aud || "") !== expectedAud) return false;
  const email = String(t.email || "").trim().toLowerCase();
  const verified = t.email_verified === true || t.email_verified === "true";
  return verified && ALLOWED_EMAILS.includes(email);
}

async function authorized(request, env) {
  const accessEmail = (request.headers.get("Cf-Access-Authenticated-User-Email") || "").trim().toLowerCase();
  const googleTok = (request.headers.get("X-Google-Token") || "").trim();
  const identityOk = (accessEmail && ALLOWED_EMAILS.includes(accessEmail)) || await verifyGoogleJwt(googleTok, env);
  if (!identityOk) return false;
  const sent = (request.headers.get("X-Publish-Key") || "").trim();
  const expected = (env.PUBLISH_KEY || "").trim();
  if (expected && sent && timingSafeEqual(sent, expected)) return true;
  return false;
}

// ---------- Articles (editor "Articles" tab) ----------
const ART_DIR = "_src/articles";
const UPLOAD_DIR = "assets/img/uploads";
const BASES = new Set(["tips", "guides", "blog"]);
const SLUG_RE = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const IMGKEY_RE = /^(?:uploads\/)?[a-z0-9][a-z0-9_-]{0,80}$/;
const DATE_RE = /^\d{4}-\d{2}-\d{2}$/;
const ART_PATH_RE = /^_src\/articles\/(?:drafts\/)?(?:tips|guides|blog)--[a-z0-9]+(?:-[a-z0-9]+)*\.json$/;
const UPLOAD_NAME_RE = /^[a-z0-9][a-z0-9-]{2,90}\.(?:webp|jpg|jpeg|png)$/;
const BLOCKED_BODY = [
  /<\s*\/?\s*(?:script|style|iframe|object|embed|svg|math|form|input|button|textarea|select|link|meta|base|template|noscript|frame|frameset|applet)\b/i,
  /\son[a-z]+\s*=/i,
  /(?:java|vb)script\s*:/i,
  /\s(?:href|src)\s*=\s*["']?\s*data:/i,
];
class HttpError extends Error { constructor(status, msg) { super(msg); this.status = status; } }

function manilaToday() { return new Date(Date.now() + 8 * 3600e3).toISOString().slice(0, 10); }
function str(v, max) { return String(v == null ? "" : v).replace(/\s+/g, " ").trim().slice(0, max); }

function cleanArticle(a, forPublish) {
  if (!a || typeof a !== "object") throw new HttpError(400, "Missing article");
  const kind = a.kind, base = a.base, slug = a.slug;
  if (kind !== "new" && kind !== "override") throw new HttpError(400, "Bad article kind");
  if (!BASES.has(base)) throw new HttpError(400, "Bad section");
  if (typeof slug !== "string" || !SLUG_RE.test(slug) || slug.length > 90) throw new HttpError(400, "Bad URL slug");
  const out = { kind, base, slug };
  for (const [k, max] of [["title", 160], ["seo", 160], ["desc", 400], ["alt", 220]]) {
    if (a[k] != null) { const v = str(a[k], max); if (v) out[k] = v; }
  }
  if (a.img != null && a.img !== "") {
    if (!IMGKEY_RE.test(String(a.img))) throw new HttpError(400, "Bad header image");
    out.img = String(a.img);
  }
  if (a.body != null) {
    const body = String(a.body);
    if (body.length > 300000) throw new HttpError(413, "Article body is too long");
    if (BLOCKED_BODY.some((re) => re.test(body))) throw new HttpError(400, "Article body contains blocked code");
    out.body = body;
  }
  for (const k of ["date", "updated"]) {
    if (a[k]) { if (!DATE_RE.test(String(a[k]))) throw new HttpError(400, "Bad " + k); out[k] = String(a[k]); }
  }
  if (kind === "new") {
    for (const k of ["title", "desc", "body", "img"]) {
      if (forPublish && !out[k]) throw new HttpError(400, "A new article needs a " + k);
    }
    if (!out.date) out.date = manilaToday();
  }
  if (forPublish) out.updated = manilaToday();
  return out;
}

function b64ToBytes(b64) {
  const bin = atob(b64);
  const u = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
  return u;
}
function imageKind(u) {
  if (u[0] === 0xff && u[1] === 0xd8 && u[2] === 0xff) return "jpg";
  if (u[0] === 0x89 && u[1] === 0x50 && u[2] === 0x4e && u[3] === 0x47) return "png";
  if (u[0] === 0x52 && u[1] === 0x49 && u[2] === 0x46 && u[3] === 0x46 && u[8] === 0x57 && u[9] === 0x45 && u[10] === 0x42 && u[11] === 0x50) return "webp";
  return "";
}
function cleanImages(list) {
  if (list == null) return [];
  if (!Array.isArray(list) || list.length > 8) throw new HttpError(400, "Too many photos (max 8 per save)");
  return list.map((im) => {
    const name = String((im && im.name) || "");
    if (!UPLOAD_NAME_RE.test(name)) throw new HttpError(400, "Bad photo name");
    const data = String((im && im.data) || "").replace(/^data:[^,]*,/, "");
    if (!/^[A-Za-z0-9+/=]+$/.test(data)) throw new HttpError(400, "Bad photo data");
    let bytes;
    try { bytes = b64ToBytes(data); } catch { throw new HttpError(400, "Bad photo data"); }
    if (bytes.length > 5 * 1024 * 1024) throw new HttpError(413, "Photo is larger than 5 MB");
    const k = imageKind(bytes), ext = name.split(".").pop().replace("jpeg", "jpg");
    if (!k || k !== ext) throw new HttpError(400, "Photo must be a real JPG, PNG or WebP file");
    return { path: `${UPLOAD_DIR}/${name}`, b64: data };
  });
}

async function gh(env, method, path, body, accept) {
  const r = await fetch(`https://api.github.com/repos/${REPO}${path}`, {
    method,
    headers: {
      Authorization: `Bearer ${env.GITHUB_PAT}`,
      Accept: accept || "application/vnd.github+json",
      "X-GitHub-Api-Version": "2022-11-28",
      "User-Agent": "mitsu-site-update",
      "Content-Type": "application/json",
    },
    body: body ? JSON.stringify(body) : undefined,
  });
  return r;
}
async function ghJson(env, method, path, body) {
  const r = await gh(env, method, path, body);
  if (!r.ok) { const e = new HttpError(502, `GitHub ${method} ${path.split("?")[0]} failed (${r.status})`); e.ghStatus = r.status; throw e; }
  return r.json();
}
async function readRepoFile(env, path) {
  const r = await gh(env, "GET", `/contents/${path}?ref=main`, null, "application/vnd.github.raw+json");
  if (r.status === 404) return null;
  if (!r.ok) throw new HttpError(502, "Could not read the article from the repo");
  return r.text();
}
async function repoFileExists(env, path) {
  const r = await gh(env, "GET", `/contents/${path}?ref=main`);
  if (r.status === 404) return false;
  if (!r.ok) throw new HttpError(502, "Could not check the repo");
  return true;
}

// One commit on main with every change (puts and deletes). Retries once if main moved meanwhile.
async function commitFiles(env, message, puts, deletes) {
  for (let attempt = 0; attempt < 2; attempt++) {
    const ref = await ghJson(env, "GET", "/git/ref/heads/main");
    const head = ref.object.sha;
    const commit = await ghJson(env, "GET", `/git/commits/${head}`);
    const tree = [];
    for (const f of puts) {
      const blob = await ghJson(env, "POST", "/git/blobs", f.b64 != null ? { content: f.b64, encoding: "base64" } : { content: f.text, encoding: "utf-8" });
      tree.push({ path: f.path, mode: "100644", type: "blob", sha: blob.sha });
    }
    for (const p of deletes) tree.push({ path: p, mode: "100644", type: "blob", sha: null });
    const newTree = await ghJson(env, "POST", "/git/trees", { base_tree: commit.tree.sha, tree });
    const newCommit = await ghJson(env, "POST", "/git/commits", { message, tree: newTree.sha, parents: [head] });
    const upd = await gh(env, "PATCH", "/git/refs/heads/main", { sha: newCommit.sha, force: false });
    if (upd.ok) return newCommit.sha;
    if (upd.status !== 422 || attempt === 1) throw new HttpError(502, "Could not save to the website repo");
  }
}

async function handleArticles(path, payload, env) {
  if (path.endsWith("/articles/drafts")) {
    const r = await gh(env, "GET", `/contents/${ART_DIR}/drafts?ref=main`);
    if (r.status === 404) return { ok: true, drafts: [] };
    if (!r.ok) throw new HttpError(502, "Could not list drafts");
    const list = (await r.json()).filter((f) => f.type === "file" && ART_PATH_RE.test(f.path)).slice(0, 40);
    const drafts = [];
    for (const f of list) {
      const raw = await readRepoFile(env, f.path);
      if (raw) { try { drafts.push({ path: f.path, article: JSON.parse(raw) }); } catch {} }
    }
    return { ok: true, drafts };
  }
  if (path.endsWith("/articles/get")) {
    const p = String(payload.path || "");
    if (!ART_PATH_RE.test(p)) throw new HttpError(400, "Bad article path");
    const raw = await readRepoFile(env, p);
    return { ok: true, article: raw ? JSON.parse(raw) : null };
  }
  if (!path.endsWith("/articles/save")) throw new HttpError(404, "Unknown route");
  const action = payload.action;
  if (!["draft", "publish", "discard", "unpublish"].includes(action)) throw new HttpError(400, "Bad action");
  const a0 = payload.article || {};
  if (!BASES.has(a0.base) || typeof a0.slug !== "string" || !SLUG_RE.test(a0.slug)) throw new HttpError(400, "Bad article");
  const name = `${a0.base}--${a0.slug}.json`;
  const pubPath = `${ART_DIR}/${name}`, draftPath = `${ART_DIR}/drafts/${name}`;
  const url = `/${a0.base}/${a0.slug}/`;
  const puts = [], deletes = [];
  let msg;
  if (action === "discard" || action === "unpublish") {
    const p = action === "discard" ? draftPath : pubPath;
    if (!(await repoFileExists(env, p))) return { ok: true, nothing: true };
    deletes.push(p);
    msg = action === "discard" ? `Editor: discard draft ${url}` : `Editor: unpublish ${url}`;
  } else {
    const art = cleanArticle(a0, action === "publish");
    const images = cleanImages(payload.images);
    const text = JSON.stringify(art, null, 2) + "\n";
    puts.push(...images);
    if (action === "draft") {
      puts.push({ path: draftPath, text });
      msg = `Editor: save draft ${url}`;
    } else {
      puts.push({ path: pubPath, text });
      if (await repoFileExists(env, draftPath)) deletes.push(draftPath);
      msg = `Editor: publish ${art.kind === "new" ? "new article" : "article edit"} ${url}`;
    }
  }
  const sha = await commitFiles(env, msg, puts, deletes);
  return { ok: true, action, url, commit: sha };
}

export default {
  async fetch(request, env) {
    const origin = request.headers.get("Origin") || "";
    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: corsHeaders(origin) });
    }
    if (request.method !== "POST") {
      return json(405, { error: "Method not allowed" }, origin);
    }
    if (!(await authorized(request, env))) {
      return json(401, { error: "Unauthorized" }, origin);
    }
    const path = new URL(request.url).pathname.replace(/\/+$/, "");
    if (path.endsWith("/guide")) {
      if (!ACCESS_GUIDE) return json(404, { error: "Guide not installed" }, origin);
      return json(200, { ok: true, guide: ACCESS_GUIDE }, origin);
    }
    if (!env.GITHUB_PAT) {
      return json(500, { error: "Publish is not connected yet" }, origin);
    }
    let payload;
    try {
      payload = await request.json();
    } catch {
      return json(400, { error: "Invalid JSON" }, origin);
    }
    if (path.includes("/articles/")) {
      try {
        return json(200, await handleArticles(path, payload || {}, env), origin);
      } catch (err) {
        return json(err.status || 500, { error: err.message || "Article request failed" }, origin);
      }
    }
    if (!payload || typeof payload !== "object" || !payload.site || !Array.isArray(payload.optionAB)) {
      return json(400, { error: "Invalid payload" }, origin);
    }
    const raw = JSON.stringify(payload);
    if (raw.length > 60000) {
      return json(413, { error: "Payload too large" }, origin);
    }
    const gh = await fetch(`https://api.github.com/repos/${REPO}/dispatches`, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${env.GITHUB_PAT}`,
        Accept: "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "mitsu-site-update",
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        event_type: "site-update",
        client_payload: payload,
      }),
    });
    if (!gh.ok) {
      return json(502, { error: "Could not start the website update" }, origin);
    }
    return json(200, { ok: true }, origin);
  },
};
