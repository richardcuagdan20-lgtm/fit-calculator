/* Auto month labels in Asia/Manila. Build-time text is the no-JS fallback. */
(function () {
  var TZ = "Asia/Manila";
  var built = window.PROMO_MONTH_BUILT || {};
  function fmt(d) {
    function one(loc, opts) {
      return new Intl.DateTimeFormat(loc, Object.assign({ timeZone: TZ }, opts)).format(d);
    }
    return {
      long: { en: one("en-US", { month: "long", year: "numeric" }), fil: one("fil-PH", { month: "long", year: "numeric" }) },
      short: { en: one("en-US", { month: "short", year: "numeric" }), fil: one("fil-PH", { month: "short", year: "numeric" }) },
      month: { en: one("en-US", { month: "long" }), fil: one("fil-PH", { month: "long" }) }
    };
  }
  var now = fmt(new Date());
  function val(kind, loc) {
    kind = kind || "long";
    loc = loc || "en";
    return (now[kind] && now[kind][loc]) || now.long.en;
  }
  document.querySelectorAll(".js-promo-month").forEach(function (el) {
    el.textContent = val(el.getAttribute("data-fmt"), el.getAttribute("data-locale"));
  });
  var skip = { SCRIPT: 1, STYLE: 1, NOSCRIPT: 1, TIME: 1, TEXTAREA: 1, CODE: 1 };
  function walk(node, fn) {
    var n = node.firstChild;
    while (n) {
      var next = n.nextSibling;
      if (n.nodeType === 3) fn(n);
      else if (n.nodeType === 1 && !skip[n.nodeName] && !(n.classList && n.classList.contains("js-promo-month"))) walk(n, fn);
      n = next;
    }
  }
  function escapeRe(s) {
    return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  }
  function isFixedFact(text, idx, needle) {
    var prev = text.slice(Math.max(0, idx - 48), idx);
    var nxt = text.slice(idx + needle.length, idx + needle.length + 24);
    if (/(January|February|March|April|May|June|July|August|September|October|November|December),?\s+(and\s+)?$/i.test(prev)) {
      if (!/^\s*(promo|offers|only|list|dealer|option|monthly|figures|valid|price)/i.test(nxt)) return true;
    }
    return false;
  }
  function replaceText(root) {
    var pairs = [];
    ["en", "fil"].forEach(function (loc) {
      ["long", "short"].forEach(function (kind) {
        var a = built[kind] && built[kind][loc];
        var b = now[kind] && now[kind][loc];
        if (a && b && a !== b) pairs.push([a, b]);
      });
    });
    ["en", "fil"].forEach(function (loc) {
      var a = built.month && built.month[loc];
      var b = now.month && now.month[loc];
      if (a && b && a !== b) {
        pairs.push(["this " + a, "this " + b]);
        pairs.push([a + " promo", b + " promo"]);
      }
    });
    if (!pairs.length) return;
    walk(root, function (tn) {
      var t = tn.nodeValue, n = t;
      pairs.forEach(function (p) {
        var re = new RegExp(escapeRe(p[0]), "g");
        n = n.replace(re, function (m, offset) {
          return isFixedFact(n, offset, m) ? m : p[1];
        });
      });
      if (n !== t) tn.nodeValue = n;
    });
  }
  var body = document.body;
  if (body) replaceText(body);
})();
