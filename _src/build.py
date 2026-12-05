import json, os, html, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from data import *
from data import PROMO_LABEL as _PL, PROMO_SHORT as _PLS, PROMO_MONTH as _PM  # promo month (data.py)
from content import GUIDES, POSTS
GUIDES=[g for g in GUIDES if g["slug"]!="ofw-car-buying-guide"]  # merged into /blog/ofw-car-buying-guide/
from drafts import DRAFT_POSTS, PUBLISH
from tracking_cfg import GADS_ID, GADS_LABEL
# Posts in drafts.py go live only when their slug is in PUBLISH.
LIVE=[a for a in DRAFT_POSTS if a["slug"] in PUBLISH]
TIPS=[a for a in LIVE if a["base"]=="tips"]
POSTS=[a for a in LIVE if a["base"]=="blog"]+POSTS
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES=[]
GA='''<!-- Google tag (gtag.js) GA4 -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-T89CH2TJS6"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','G-T89CH2TJS6');</script>'''
if GADS_ID: GA=GA.replace("gtag('config','G-T89CH2TJS6');","gtag('config','G-T89CH2TJS6');gtag('config','"+GADS_ID+"');")  # Ads tag site-wide so gclid is captured on landing
ADDR="Richard Cuagdan, authorized Mitsubishi sales executive, serving San Jose del Monte (SJDM), Bulacan and Quezon City"
AREAS=[{"@type":"City","name":"San Jose del Monte","alternateName":"SJDM","containedInPlace":{"@type":"AdministrativeArea","name":"Bulacan"}},{"@type":"City","name":"Quezon City"}]
import urllib.parse as _up
AREAS=AREAS+[{"@type":"AdministrativeArea","name":"Bulacan"}]
# Not the dealership entity: a ProfessionalService named after Richard (independent personal sales page). City only, no street address.
DEALER={"@type":"ProfessionalService","@id":D+"/#dealer","name":"Richard Cuagdan, Mitsubishi Sales Executive SJDM Bulacan","alternateName":["Mitsubishi SJDM Bulacan by Richard Cuagdan","Mitsubishi San Jose del Monte (SJDM) Bulacan","Richard Cuagdan Mitsubishi San Jose del Monte"],"description":"Independent personal sales page of Richard Dennis Cuagdan, an authorized Mitsubishi sales executive serving San Jose del Monte (SJDM), Bulacan. Not the website of Mitsubishi Motors Philippines Corporation.","founder":{"@id":D+"/#richard"},"sameAs":[FB],"brand":{"@type":"Brand","name":"Mitsubishi"},"address":{"@type":"PostalAddress","addressLocality":"San Jose del Monte","addressRegion":"Bulacan","addressCountry":"PH"},
 "telephone":TEL,"areaServed":AREAS,
 "openingHoursSpecification":[{"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"],"opens":HOURS_OPEN,"closes":HOURS_CLOSE}],
 "url":D+"/"}
PERSON={"@type":"Person","@id":D+"/#richard","name":"Richard Dennis Cuagdan","alternateName":"Richard Cuagdan","jobTitle":"Sales Executive","description":"Authorized Mitsubishi sales executive in San Jose del Monte (SJDM), Bulacan","knowsAbout":["Mitsubishi vehicles","Car financing in the Philippines","Bank auto loans"],"telephone":TEL,"image":[D+"/assets/img/richard-600.webp",D+"/assets/img/richard/xpander-1x1.jpg"],"worksFor":{"@id":D+"/#dealer"},"areaServed":AREAS,"url":D+"/about/","sameAs":[FB,MSG]}
PX='''<!-- Meta Pixel -->
<script>try{!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');fbq('init','1820790069172672');fbq('track','PageView');}catch(_){}</script>'''
CL='''<!-- Microsoft Clarity -->
<script>try{(function(c,l,a,r,i,t,y){c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);})(window,document,"clarity","script","z0ztjrla58");}catch(_){}</script>
'''
SUF0=" | Richard Cuagdan, Mitsubishi SJDM Bulacan"
V4="V4:true" in open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"assets","lead.js")).read()  # status page flag lives in assets/lead.js
NAV=[("/","Home"),("/cars/","Cars"),("/tips/","Guides & Tips"),("/apply/","Apply Now"),("/test-drive/","Book a Test Drive"),("/about/","About"),("/contact/","Contact")]
# Guides & Tips (2026-10-29): ONE combined article index at /tips/; /blog/, /guides/, /promos-tips/ are redirect stubs to it.
GT="/tips/"; GT_EN="Guides & Tips"; GT_TL="Guides at Tips"
GT_PFX=("/tips/","/blog/","/guides/")
GT_LAND=set()  # landing-guide paths, filled by landing.py
from figs import FIGS
ILLS=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"ill_sizes.json")))
def e(s): return html.escape(s,quote=True)

def _promo_month_built():
    return {"long":{"en":PROMO_LABEL,"fil":PROMO_LABEL_FIL},"short":{"en":PROMO_SHORT,"fil":PROMO_SHORT_FIL},"month":{"en":PROMO_MONTH,"fil":PROMO_MONTH_FIL}}
def _promo_month_script():
    js=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"promo_month.js")).read()
    return '<script id="promo-month-js">window.PROMO_MONTH_BUILT='+json.dumps(_promo_month_built(),ensure_ascii=False)+";\n"+js+"</script>"
def _promo_month_fixed_fact(text,start,needle):
    """True when month+year is a dated list like 'October, November and December 2026', not a promo label."""
    import re
    prev=text[max(0,start-48):start]
    nxt=text[start+len(needle):start+len(needle)+24]
    if re.search(r"(January|February|March|April|May|June|July|August|September|October|November|December),?\s+(and\s+)?$",prev,re.I):
        if not re.match(r"\s*(promo|offers|only|list|dealer|option|monthly|figures|valid|price)",nxt,re.I):
            return True
    return False
def _wrap_promo_months_body(body):
    import re
    skip_open=re.compile(r'^<(script|style|noscript|time|textarea|code)\b',re.I)
    skip_close=re.compile(r'^</(script|style|noscript|time|textarea|code)>',re.I)
    parts=re.split(r'(<[^>]+>)',body); skip=0; inside=0; out=[]
    def sub(text,needle,kind,loc):
        if not needle or needle not in text: return text
        locattr=(' data-locale="'+loc+'"') if loc!="en" else ""
        span='<span class="js-promo-month" data-fmt="'+kind+'"'+locattr+">"+needle+"</span>"
        out=[]; i=0
        while True:
            n=text.find(needle,i)
            if n<0: out.append(text[i:]); break
            if _promo_month_fixed_fact(text,n,needle): out.append(text[i:n+len(needle)]); i=n+len(needle)
            else: out.append(text[i:n]+span); i=n+len(needle)
        return "".join(out)
    def wrap_text(t):
        if not t: return t
        for needle,loc in ((PROMO_LABEL,"en"),(PROMO_LABEL_FIL,"fil")): t=sub(t,needle,"long",loc)
        for needle,loc in ((PROMO_SHORT,"en"),(PROMO_SHORT_FIL,"fil")): t=sub(t,needle,"short",loc)
        for month,loc in ((PROMO_MONTH,"en"),(PROMO_MONTH_FIL,"fil")):
            locattr=(' data-locale="'+loc+'"') if loc!="en" else ""
            span='<span class="js-promo-month" data-fmt="month"'+locattr+">"+month+"</span>"
            t=t.replace("this "+month,"this "+span)
            t=t.replace(month+" promo",span+" promo")
        return t
    for part in parts:
        if part.startswith("<"):
            if skip_open.match(part): skip+=1
            elif skip_close.match(part): skip=max(0,skip-1)
            if re.match(r'<span\b[^>]*\bjs-promo-month\b',part,re.I): inside+=1
            elif part.lower().startswith("</span>") and inside: inside-=1
            out.append(part)
        elif skip or inside: out.append(part)
        else: out.append(wrap_text(part))
    return "".join(out)
def stamp_promo_month(html):
    import re
    if not html: return html
    m=re.search(r'(<body\b[^>]*>)(.*)(</body>)',html,re.S|re.I)
    if m:
        html=html[:m.start()]+m.group(1)+_wrap_promo_months_body(m.group(2))+m.group(3)+html[m.end():]
    if 'id="promo-month-js"' not in html:
        script=_promo_month_script()
        if "</body>" in html: html=html.replace("</body>",script+"\n</body>",1)
        elif "</html>" in html: html=html.replace("</html>",script+"\n</html>",1)
    return html

def page(path,title,desc,body,ld=None,ogtype="website",img="/assets/img/xpglx_x37.webp",noindex=False,crumbs=None,og=None,cta=True):
    url=D+path
    import og as _og
    ogimg=og or _og.make(path,_og.heading(path,title,crumbs,[SUF0," | Mitsubishi Motors"]),img)
    if title.endswith(SUF0):
        base_=title[:-len(SUF0)]
        title=next(base_+x for x in [" | Mitsubishi Motors by Richard Dennis Cuagdan"," | Mitsubishi Motors by Richard Cuagdan"," | Mitsubishi by Richard Cuagdan",""] if len(base_+x)<=65)
    graph=[DEALER,PERSON]+(ld or [])
    if crumbs:
        graph.append({"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":D+p} for i,(p,n) in enumerate(crumbs)]})
    cur=lambda p:(p==path or (p!="/" and path.startswith(p)))
    def item(p,n):
        act=cur(p) or (p==GT and (path.startswith(GT_PFX) or path in GT_LAND))
        lbl=f'<span class="nv-en">{e(GT_EN)}</span><span class="nv-tl" lang="fil">{e(GT_TL)}</span>' if p==GT else e(n)
        return f'<a href="{p}"{" aria-current=\"page\"" if act else ""}>{lbl}</a>'
    def dd(lbl,items,key):
        on=any(cur(p) for p,_ in items)
        return (f'<details class="dd"{" data-on" if on else ""}><summary>{e(lbl)}</summary><div class="ddp">'
                +"".join(item(p,n) for p,n in items)+'</div></details>')
    nav=(item("/","Home")
        +dd("Cars",[("/cars/","All models and prices"),("/mitsubishi-price-list-philippines/","Price list"),("/mitsubishi-hybrid-phev/","Mitsubishi PHEV / hybrid"),("/promos/","Promos"),("/test-drive/","Book a test drive"),("/brochures/","Brochures (PDF)")],"cars")
        +item(GT,GT_EN)
        +dd("Apply",[("/apply/","Apply now"),("/loan-assessment/","Loan Application Assessment"),("/budgetcalculator/","Compute my monthly")],"apply")
        +item("/about/","About")+item("/contact/","Contact"))
    bc=""
    if crumbs:
        bc='<nav class="bc" aria-label="Breadcrumb"><div class="w">'+" <span>/</span> ".join(f'<a href="{p}">{e(n)}</a>' for p,n in crumbs[:-1])+f' <span>/</span> <span aria-current="page">{e(crumbs[-1][1])}</span></div></nav>'
    cta_html=(f'''<section class="cta"><div class="w">
<h2>Estimate your monthly in a minute</h2>
<p>Choose a car, a down payment and a term to see an estimated monthly, compared with the official promo for that unit.</p>
<p class="row"><a class="btn" href="/budgetcalculator/">Compute my monthly</a> <a class="btn ghost" href="{MSG}" rel="noopener" data-msgr="cta-band">Message Richard on Messenger</a></p>
</div></section>
''' if cta else "")
    h=f'''<!doctype html>
<html lang="en-PH">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{GA}
{PX}
{CL}<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{'<meta name="robots" content="noindex">' if noindex else ''}
<link rel="canonical" href="{url}">
<meta property="og:type" content="{ogtype}">
<meta property="og:site_name" content="Mitsubishi Motors by Richard Dennis Cuagdan">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{D}{ogimg}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:type" content="image/jpeg">
<meta name="twitter:image" content="{D}{ogimg}">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta property="og:locale" content="en_PH">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0b0b0c">
<link rel="icon" href="/favicon.ico?v=2" sizes="48x48">
<link rel="icon" href="/assets/favicon.svg?v=2" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png?v=2">
<link rel="manifest" href="/site.webmanifest?v=2">
<link rel="stylesheet" href="/assets/site.css">
<script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@graph":graph},ensure_ascii=False)}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="hd"><div class="w hdi">
<a class="brand" href="/"><svg viewBox="0 -15.465 224.9 224.9" width="26" height="26" aria-hidden="true"><path fill="#e60012" d="m112.45 0 38.42 65.13-38.42 65.12L74.03 65.6Zm0 130.25h74.96l37.49 63.72h-74.97zm0 0H37.48L0 193.97h74.97z"/></svg><span class="bt"><b>Mitsubishi Motors</b><small>By Richard Dennis Cuagdan</small></span></a>
<a class="pbtn" href="/promos/">Promos</a><button class="mt" aria-expanded="false" aria-controls="nav" onclick="var n=document.getElementById('nav');var o=n.classList.toggle('open');this.setAttribute('aria-expanded',o)">Menu</button>
<nav id="nav" class="nav" aria-label="Main">{nav}<a class="btn sm" href="{MSG}" rel="noopener" data-msgr="header">Message Richard<span class="xl"> on Messenger</span></a></nav>

</div></header>
{bc}
<main id="main">
{body}
{cta_html}</main>
<footer class="ft"><div class="w">
<div class="fg">
<div><p class="fb">Richard Dennis Cuagdan</p><p>Authorized Mitsubishi Sales Executive</p><p>{SERVICE_AREA}</p><p>Mobile: <a href="tel:{TEL}">{TELD}</a></p><p>Showroom hours: {HOURS}</p><p><a class="btn sm" href="/apply/">Apply Now</a></p></div>
<div><p class="fb">Explore</p><p><a href="/cars/">Cars</a> · <a href="/promos/">Promos</a> · <a href="/brochures/">Brochures</a> · <a href="/tips/">Guides &amp; Tips</a></p><p><a href="/apply/">Apply</a> · <a href="/test-drive/">Book a Test Drive</a> · <a href="/about/">About</a> · <a href="/contact/">Contact</a> · <a href="/privacy/">Privacy</a></p></div>
</div>
<p class="fsoc"><a class="fbl" href="{FB}" target="_blank" rel="noopener" aria-label="Mitsubishi Motors by Richard Dennis Cuagdan on Facebook"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path fill="currentColor" d="M24 12a12 12 0 1 0-13.9 11.9v-8.4H7.1V12h3V9.4c0-3 1.8-4.7 4.5-4.7 1.3 0 2.7.2 2.7.2v3h-1.5c-1.5 0-2 .9-2 1.9V12h3.4l-.5 3.5h-2.9v8.4A12 12 0 0 0 24 12z"/></svg><span>Facebook</span></a> <a class="fbl" href="{MSG}" target="_blank" rel="noopener" aria-label="Message Mitsubishi Motors by Richard on Messenger"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path fill="currentColor" d="M12 2C6.4 2 2 6.1 2 11.7c0 2.9 1.2 5.5 3.2 7.2v3.5l3-1.7c1.2.3 2.4.5 3.8.5 5.6 0 10-4.1 10-9.6S17.6 2 12 2zm1 12.9-2.5-2.7-5 2.7 5.5-5.8 2.6 2.7 4.9-2.7-5.5 5.8z"/></svg><span>Messenger</span></a></p>
<p class="disc">Richard Dennis Cuagdan is an authorized Mitsubishi sales executive. This is his personal sales website and is not the official website of Mitsubishi Motors Philippines Corporation. Prices, monthly amortizations and freebies are dealer promos, subject to bank approval and change without notice. Mitsubishi names and logos belong to their respective owners.</p>
<p class="cp">© 2026 Richard Dennis Cuagdan · Mitsubishi SJDM, San Jose del Monte, Bulacan · <a class="adm" href="https://script.google.com/macros/s/AKfycbxkJ1e4Z-Sy0vspk2V7mQwYa1X1lBOgWnR8uk61zXJMykX0zx1zVsM4cDLL86rK9CNK/exec" rel="nofollow noopener" target="_blank" style="opacity:.55;font-size:.9em;color:inherit">Admin</a> · <a class="adm" href="/update/" rel="nofollow" style="opacity:.55;font-size:.9em;color:inherit">Editor</a></p>
</div></footer>

</body>
</html>
'''
    h=stamp_promo_month(h)
    d=R+path; os.makedirs(d,exist_ok=True)
    open(d+"index.html","w").write(h)
    if not noindex: PAGES.append(path)

def img(k,alt,eager=False,cls=""):
    return f'<img src="/assets/img/{k}.webp" alt="{e(alt)}" width="640" height="427" {"fetchpriority=\"high\"" if eager else "loading=\"lazy\""} decoding="async"{f" class=\"{cls}\"" if cls else ""}>'

# ---------- Richard photos (assets/img/richard/, made by /workspace/loanapp/photos/make_photos.py)
RXCAR={"xpander":"Xpander","xforce":"Xforce","mirage":"Mirage G4","destinator":"Destinator"}
RXMODEL={"xpander":"xpander","xforce":"xforce","mirage-g4":"mirage","destinator":"destinator"}
def rx_alt(c): return f"Richard Cuagdan, Mitsubishi Car Sales Executive, beside the Mitsubishi {RXCAR[c]}"
def rx_og(c): return f"/assets/img/richard/og-{c}.jpg"
def rx_card(c,cap="",eager=False,ratio="16x9",cls="rx"):
    """clean photo of Richard; optional single short caption line only where nothing nearby introduces him"""
    b=f"/assets/img/richard/{c}-{ratio}";sm,w,h,bw={"16x9":("800",800,450,1600),"1x1":("640",640,640,1200),"4x5":("480",480,600,960)}[ratio]
    sz="(min-width:900px) 420px, min(calc(100vw - 40px), 420px)" if ratio=="4x5" else "(min-width:800px) 720px, calc(100vw - 40px)"
    ld='loading="eager" fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<figure class="{cls}"><picture><source type="image/webp" srcset="{b}-{sm}.webp {sm}w, {b}.webp {bw}w" sizes="{sz}">'
            f'<img src="{b}-{sm}.jpg" alt="{e(rx_alt(c))}" width="{w}" height="{h}" {ld} decoding="async"></picture>'
            +(f'<figcaption class="rxc">{cap}</figcaption>' if cap else '')+'</figure>')
# ---------- HERO MODULE: one CTA only ("View Promos" -> /promos/). Messenger/compute/apply live in header + in-page sections.
HERO_CTA={"en":"View Promos","tl":"Tingnan ang Promos"}
def hero_cta(href="/promos/",lang="en",src="hero"):
    return f'<p class="row hcta"><a class="btn" href="{href}" data-herocta="{e(src)}">{HERO_CTA.get(lang,HERO_CTA["en"])}</a></p>'
def hero(title,sub,media="",kick="",cta_href="/promos/",lang="en",src="hero",cls="hero",extra=""):
    """reusable hero: kicker, h1, lead, exactly ONE CTA, optional media (e.g. rx_card 4:5 / img himg)"""
    k=f'<p class="kick">{kick}</p>' if kick else ""
    return f'<section class="{cls}"><div class="w hgrid"><div>{k}<h1>{title}</h1><p class="lead">{sub}</p>{extra}{hero_cta(cta_href,lang,src)}</div>{media}</div></section>'
def rx_pick(slug):
    s=slug.lower();hits=[(s.find(k),c) for k,c in (("xforce","xforce"),("destinator","destinator"),("mirage","mirage"),("xpander","xpander")) if k in s and not (k=="xpander" and "xpander-cross" in s and s.count("xpander")==1)]
    return min(hits)[1] if hits else None
def rx_bio(c=None,tl=False):
    c=c or "xpander";b=f"/assets/img/richard/{c}-1x1-240"
    w=("Isinulat ni","Tungkol kay Richard","I-message si Richard sa Messenger") if tl else ("Written by","About Richard","Message Richard on Messenger")
    return (f'<aside class="abio"><picture><source type="image/webp" srcset="{b}.webp"><img src="{b}.jpg" alt="{e(rx_alt(c))}" width="240" height="240" loading="lazy" decoding="async"></picture>'
            f'<div><p class="abn">{w[0]} Richard Cuagdan, Mitsubishi Car Sales Executive</p><p class="abd">Mitsubishi SJDM · San Jose del Monte, Bulacan</p>'
            f'<p class="abl"><a href="/about/">{w[1]}</a> · <a href="{MSG}" rel="noopener">{w[2]}</a></p></div></aside>')

def vcard(v,m):
    promo=f'<a class="btn sm ghost dk" href="/promos/#{m["slug"]}">See promo</a>' if v["promo"] else f'<a class="btn sm ghost dk" href="{MSG}" rel="noopener">Ask for the latest promo</a>'
    return f'''<article class="card vc">{img(v["img"],f"Mitsubishi {v['n']}")}
<div class="pad"><h3>{e(v["n"])}</h3><p class="srp">SRP <b>{srp_txt(v)}</b></p><p class="muted">All-in packages with freebies, ask for details.</p><p class="row">{promo} <a class="btn sm" href="/apply/?unit={v['id']}">Apply for this unit</a> <a class="btn sm ghost dk" href="/test-drive/?unit={v['id']}">Book a Test Drive</a></p></div></article>'''

def offers_ld(m):
    out=[]
    for v in m["variants"]:
        p={"@type":["Product","Car"],"name":"Mitsubishi "+v["n"],"model":m["name"],"bodyType":m["cat"],"manufacturer":{"@type":"Organization","name":"Mitsubishi Motors"},"url":D+f"/cars/{m['slug']}/","brand":{"@type":"Brand","name":"Mitsubishi"},"image":D+"/assets/img/"+v["img"]+".webp","category":m["cat"]}
        if v["srp"]:
            p["offers"]={"@type":"Offer","price":v["srp"],"priceCurrency":"PHP","availability":"https://schema.org/InStock","itemCondition":"https://schema.org/NewCondition","seller":{"@id":D+"/#dealer"},"url":D+f"/cars/{m['slug']}/"}
        out.append(p)
    return out

ALLIN_HTML="<ul class='ticks'>"+"".join(f"<li>{x}</li>" for x in ALLIN)+"</ul>"
FREE_HTML="<ul class='ticks'>"+"".join(f"<li>{x}</li>" for x in FREEBIES)+"</ul>"
def from_txt(m):
    s=srp_from(m); return f'SRP from <b>{f(s)}</b>' if s else 'Ask for price'
UNIT_OPTS="".join(f'<optgroup label="{e(m["name"])}">'+"".join(f'<option value="{e(v["n"])}" data-id="{v["id"]}" data-model="{m["slug"]}">{e(v["n"])}</option>' for v in m["variants"])+'</optgroup>' for m in MODELS)
import re as _re0
def _dpv(l):
    m=_re0.search(r"([\d.]+)K",l); return int(float(m.group(1))*1000) if m else 0
CALCD=[{"slug":m["slug"],"name":m["name"],"v":[{"id":v["id"],"n":v["n"],"srp":v["srp"] or (v["promo"] or {}).get("srp"),"fuel":(v["promo"] or {}).get("fuel"),"p":[{"dp":_dpv(l),"mo":mo} for l,mo in (v["promo"] or {}).get("opts",[])]} for v in m["variants"] if (v["srp"] or (v["promo"] or {}).get("srp"))]} for m in MODELS]
def CALC(src): return f'<div data-rpcalc data-src="{src}"></div><script type="application/json" id="calc-data">{json.dumps(CALCD,ensure_ascii=False)}</script><script src="/assets/calc.js" defer></script>'
LACTA='<aside class="lacta"><h2>Will you qualify for a car loan?</h2><p>Find out in 3 minutes with the free AI Car Loan Application Assessment. No documents needed. Your result is a Pre-qualified estimate; financing is subject to bank approval.</p><a class="btn" href="/loan-assessment/">Start the AI Car Loan Application Assessment</a></aside>'
LACTA_TL='<aside class="lacta"><h2>Pasok ka ba sa car loan?</h2><p>Alamin sa loob ng 3 minuto gamit ang libreng AI Car Loan Application Assessment. Walang documents na kailangan.</p><a class="btn" href="/loan-assessment/?lang=tl">Simulan ang AI Car Loan Application Assessment</a></aside>'
CONSENT='<label class="chk"><input type="checkbox" id="consent" required> <span>I agree to the collection and processing of my personal information under the Data Privacy Act of 2012 (RA 10173), as described in the <a href="/privacy/">Privacy Policy</a>, so Richard Cuagdan can contact me about this inquiry.</span></label><p class="er" id="e_consent" hidden>Please tick the consent box.</p>'

def hero_intro_video():
    return open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"hero_intro.html")).read()

# ---------- HOME
feat="".join(f'''<a class="card mc" href="/cars/{m['slug']}/">{img(m['img'],f"Mitsubishi {m['name']}")}<div class="pad"><p class="kick">{e(m['cat'])}</p><h3>{m['name']}</h3><p class="low">{from_txt(m)}</p></div></a>''' for m in MODELS)
page("/","Mitsubishi SJDM, San Jose del Monte Bulacan: Promos & Prices",
 "Mitsubishi in San Jose del Monte, Bulacan with Richard Cuagdan, authorized sales executive: 2026 price list, low down payment promos, test drives and loan help.",
hero("Mitsubishi in SJDM (San Jose del Monte), Bulacan: explained clearly, financed sensibly.","Official SRPs, this month's all-in down payment and monthly promos, and help with your bank application for employed buyers, business owners and OFWs.",hero_intro_video(),kick="Richard Cuagdan · Authorized Mitsubishi Sales Executive · SJDM, Bulacan",src="home",cls="hero hero-vid")+f'''
<div class="w">{LACTA}</div>
<section class="sec"><div class="w">
<h2>The 2026 Mitsubishi lineup</h2>
<p class="sub">Starting SRP per model from the official price list. Tap a model for every variant, or <a href="/promos/">see this month's promo figures</a>, including Zero DP Promo on select units (subject to bank approval). Every unit has two promo options on the <a href="/promos/">promos page</a>.</p>
<div class="grid g3">{feat}</div>
<p class="note">{SRPNOTE}</p>
<p><a class="more" href="/cars/">View all current models →</a> <a class="more" href="/brochures/">Read brochures (PDF) →</a> <a class="more" href="/destinator/">Destinator guide →</a> <a class="more" href="/mitsubishi-hybrid-phev/">Mitsubishi PHEV / hybrid →</a></p>
</div></section>
<section class="sec alt"><div class="w">
<h2>Why buy from Richard</h2>
<div class="grid g3">
<div class="feat"><h3>Straight answers on the monthly</h3><p>You see the SRP, the down payment and the monthly side by side before you commit to anything, so there are no surprises on release day.</p></div>
<div class="feat"><h3>Help with your bank application</h3><p>I walk you through the requirements for your situation, whether you're employed, running a business or working abroad, and follow up with the bank for you.</p></div>
<div class="feat"><h3>OFW families welcome</h3><p>Applying from abroad or buying for a family member at home is common. I coordinate with you online and with your family here in the Philippines.</p></div>
<div class="feat"><h3>Personal, hands-on service</h3><p>One point of contact from your first question through test drive, approval and release. Message me any time and I'll get back to you.</p></div>
<div class="feat"><h3>All-in packages</h3><p>Promos include LTO registration, insurance, chattel mortgage and more. <a href="/guides/what-all-in-includes/">Here's what "all-in" covers</a>.</p></div>
<div class="feat"><h3>Local to SJDM</h3><p>The showroom is in San Jose del Monte, Bulacan, close to Caloocan, Quezon City, Norzagaray and Santa Maria.</p></div>
</div></div></section>
<section class="sec"><div class="w rel">
<figure class="relfig"><picture><source type="image/webp" srcset="/assets/img/releases/handover-1.webp?v=1"><img src="/assets/img/releases/handover-1.jpg?v=1" alt="Release day handover of a new Mitsubishi in San Jose del Monte (SJDM)" width="1600" height="2133" loading="lazy" decoding="async"></picture><figcaption class="rxc">Release day in San Jose del Monte (SJDM).</figcaption></figure>
<div>
<p class="kick">Recent releases</p>
<h2>Handover day in SJDM, San Jose del Monte</h2>
<p>A written review is not required to see what release day looks like. This is a recent unit I handed over in San Jose del Monte (SJDM): inspected, documented, and ready to drive home.</p>
<p>I stay with you from the first viewing through the paperwork, so handover feels clear instead of rushed. You inspect the unit, we check the documents and freebies, and you leave with the keys.</p>
<p class="row"><a class="btn" href="/contact/">Ask about your release day</a> <a class="btn ghost dk" href="/tips/new-car-release-day-checklist/">Release day checklist</a></p>
</div>
</div></section>
<section class="sec alt"><div class="w"><h2>Popular guides for SJDM buyers</h2><div class="grid g3">
<a class="card pad mc" href="/mitsubishi-sjdm-bulacan/"><h3>Mitsubishi SJDM Bulacan</h3><p class="muted">Promos, test drive and directions</p></a>
<a class="card pad mc" href="/mitsubishi-casa-bulacan/"><h3>Mitsubishi casa Bulacan</h3><p class="muted">What "casa" means and how buying works</p></a>
<a class="card pad mc" href="/tips/mitsubishi-buying-guide-sjdm-bulacan/"><h3>Buying a Mitsubishi in SJDM</h3><p class="muted">Step-by-step for Bulacan buyers</p></a>
<a class="card pad mc" href="/tips/car-financing-bulacan/"><h3>Car financing in Bulacan</h3><p class="muted">Low down payment options explained</p></a>
<a class="card pad mc" href="/tips/best-mitsubishi-for-sjdm-manila-commute/"><h3>SJDM to Manila commute</h3><p class="muted">Which unit fits your daily drive</p></a>
<a class="card pad mc" href="/tips/mitsubishi-bulacan-areas-served/"><h3>Areas I serve</h3><p class="muted">Bulacan and north Metro Manila</p></a>
<a class="card pad mc" href="/tips/mirage-hatchback-down-payment-monthly-sjdm/"><h3>Mirage hatchback down payment and monthly</h3><p class="muted">Entry hatchback financing guide</p></a>
<a class="card pad mc" href="/mirage-g4-downpayment-and-monthly/"><h3>Mirage G4 downpayment and monthly</h3><p class="muted">First-car financing guide</p></a>
<a class="card pad mc" href="/triton-downpayment-and-monthly/"><h3>Triton downpayment and monthly</h3><p class="muted">Pickup financing guide</p></a>
<a class="card pad mc" href="/l300-monthly-installment/"><h3>L300 monthly installment</h3><p class="muted">For negosyo buyers</p></a>
</div></div></section>
<section class="sec"><div class="w split">
<div><h2>Visit the showroom</h2><p><b>Richard Cuagdan, Mitsubishi SJDM</b><br>San Jose del Monte, Bulacan</p><p>{HOURS}</p><p>{OFFICE_NOTE}</p><p class="row"><a class="btn" href="{MSG}" rel="noopener" data-msgr="home-visit">Message Richard on Messenger</a> <a class="btn ghost" href="/contact/">Contact details</a></p></div>
<div><h2>New to car financing?</h2><ul class="links"><li><a href="/guides/how-car-financing-works-philippines/">How car financing works in the Philippines</a></li><li><a href="/guides/car-loan-requirements/">Documents you need for a car loan</a></li><li><a href="/guides/zero-dp-vs-low-dp/">Choosing your down payment</a></li><li><a href="/blog/ofw-car-buying-guide/">OFW car-buying guide</a></li></ul></div>
</div></section>''', ld=[{"@type":"WebSite","@id":D+"/#site","name":"Mitsubishi Motors by Richard Dennis Cuagdan","url":D+"/"}])

# ---------- BROCHURES (links to official MMPC PDFs; not re-hosted). Verified 200 application/pdf 2026-11-02.
_BU="https://www.mitsubishi-motors.com.ph/content/dam/mitsubishi-motors-ph/images/brochures/current-brochures/"
BRO=[("mirage","Mirage","Hatchback","Compact, frugal hatchback built for easy city parking and low running costs.","0.9 MB","mirage","Mirage"),
 ("mirage-g4","Mirage G4","Sedan","An efficient first sedan with a usable trunk for daily commutes and weekend trips.","2.2 MB","mirage-g4","Mirage G4"),
 ("xforce","XFORCE","Compact SUV","A stylish compact SUV with high ground clearance and a tech-forward cabin.","4.7 MB","xforce","XFORCE"),
 ("xpander","Xpander","7-seater MPV","A roomy seven-seat family MPV with flexible seating and a comfortable ride.","2.6 MB","xpander","Xpander"),
 ("xpander-cross","Xpander Cross","7-seater MPV · Xpander variant","The crossover-styled Xpander variant: crossover styling on the same practical seven-seat platform.","2.4 MB","xpander","Xpander Cross"),
 ("destinator","Destinator","7-seater SUV","A modern seven-seat SUV for families who want more space and presence.","4.4 MB","destinator","Destinator"),
 ("outlander-phev","Outlander PHEV","Plug-in hybrid SUV","A plug-in hybrid SUV with electric driving for short trips and all-wheel control.","4.4 MB","outlander-phev","Outlander PHEV"),
 ("montero-sport","Montero Sport","7-seater diesel SUV","A body-on-frame diesel SUV ready for long drives, rough roads and full loads.","2.9 MB","montero-sport","Montero Sport"),
 ("triton-gl","Triton GL","Pickup","A no-nonsense workhorse pickup trim for fleets, farms and small businesses.","5.4 MB","triton","Triton GL"),
 ("triton-glx","Triton GLX","Pickup","The well-equipped Triton for owners who use their pickup for both work and family.","15.2 MB","triton","Triton GLX"),
 ("l300","L300","Commercial","A proven diesel cab-and-chassis for delivery, hauling and negosyo use.","0.5 MB","l300","L300"),
 ("versa-van","Versa Van","15-seater diesel van","A 15-seat diesel van for shuttles, school service and large groups.","13.1 MB","versa-van","Versa Van")]
BROM={}
for _k,_n,*_r in BRO: BROM.setdefault(_r[3],[]).append((_k,_n))
def _bpdf(n):
    return _BU+n.replace(' ','%20')+'%20Brochure.pdf'
def _bview(n):
    raw="https://www.mitsubishi-motors.com.ph/content/dam/mitsubishi-motors-ph/images/brochures/current-brochures/"+n+" Brochure.pdf"
    return "https://docs.google.com/gview?embedded=true&url="+_up.quote(raw, safe='')
def bro_link(slug):
    if slug not in BROM: return ""
    return '<section class="sec"><div class="w"><h2>Official brochure</h2><p>'+" · ".join(f'<a class="more" href="/brochures/{k}/">Read brochure: {e(n)} →</a>' for k,n in BROM[slug])+'</p><p class="muted">Brochure SRPs may differ from this month\'s promo. See all <a href="/brochures/">Mitsubishi brochures</a>.</p></div></section>'

# ---------- CARS index
cards="".join(f'''<a class="card mc" href="/cars/{m['slug']}/">{img(m['img'],f"Mitsubishi {m['name']}")}<div class="pad"><p class="kick">{e(m['cat'])}</p><h3>{m['name']}</h3><p class="muted">{len(m['variants'])} variant{'s' if len(m['variants'])>1 else ''}</p><p class="low">{from_txt(m)}</p></div></a>''' for m in MODELS)
page("/cars/","Mitsubishi Price List 2026 SJDM, San Jose del Monte Bulacan",
 "Mitsubishi price list 2026 in SJDM, San Jose del Monte, Bulacan: Mirage, Mirage G4, Xpander (incl. Xpander Cross), Xforce, Destinator, Outlander PHEV, Montero Sport, Triton, L300 and Versa Van with official SRPs.",
f'''<section class="ph"><div class="w"><h1>Mitsubishi price list 2026 in SJDM, San Jose del Monte: every model and SRP</h1><p class="lead">Browse every current model and variant with its official SRP. Promo packages are all-in and come with freebies.</p></div></section>
<section class="sec"><div class="w"><div class="grid g3">{cards}</div><p class="note">{SRPNOTE}</p><p><a class="more" href="/destinator/">Destinator guide →</a> <a class="more" href="/mitsubishi-hybrid-phev/">Mitsubishi PHEV / hybrid →</a></p><p class="row"><a class="btn" href="/promos/">See {_PM} promos</a> <a class="btn ghost dk" href="/brochures/">Read brochures (PDF)</a></p></div></section>''',
 crumbs=[("/","Home"),("/cars/","Cars")])

from PIL import Image as _PI
def _bsz(k):
    try: return _PI.open(f"assets/brochures/{k}.webp").size
    except Exception: return (360,500)
BROCSS='<style>.bros{grid-template-columns:1fr 1fr;gap:16px}@media(min-width:960px){.bros{grid-template-columns:repeat(3,1fr);gap:24px}}.bros .card{padding:16px}.bcov{display:block;background:#eceef0;border-radius:10px;padding:12px;text-align:center;margin:0 0 8px}.bcov img{display:block;width:auto;max-width:160px;max-height:210px;height:auto;object-fit:contain;margin:0 auto;box-shadow:0 6px 18px rgba(0,0,0,.18),0 1px 3px rgba(0,0,0,.12);border-radius:2px}.bcap{font-size:11px;color:#777;margin:0 0 8px}.bros h3{margin:0 0 12px;font-size:18px}.bros .kick{margin-bottom:.4em}.bros .row{flex-direction:column;align-items:stretch;gap:8px}.bros .btn{text-align:center}@media(max-width:600px){.bros{gap:10px}.bros .card{padding:12px}.bcov{padding:8px}.bcov img{max-width:130px;max-height:170px}}</style>'
def _bcov(k,n):
    w,h=_bsz(k)
    return (
        f'<a class="bcov" href="/brochures/{k}/" data-brochure-read="{e(n)}">'
        f'<img src="/assets/brochures/{k}.webp" width="{w}" height="{h}" loading="lazy" decoding="async" '
        f'alt="Mitsubishi {e(n)} official brochure cover"></a>'
    )
_card_bits=[]
for k,n,c,_,_,_,_ in BRO:
    _card_bits.append(
        f'<div class="card pad bro" id="{k}">{_bcov(k,n)}'
        f'<p class="kick">{e(c)}</p><h3>Mitsubishi {e(n)}</h3>'
        f'<p class="row"><a class="btn sm" href="/brochures/{k}/" data-brochure-read="{e(n)}">Read brochure</a> '
        f'<a class="btn ghost dk sm" href="{_bpdf(n)}" target="_blank" rel="noopener" data-brochure="{e(n)}">Download official PDF</a></p></div>'
    )
cards="".join(_card_bits)
page("/brochures/","Mitsubishi Brochures 2026 | SJDM, San Jose del Monte",
 "Read official Mitsubishi brochures (PDF) for every 2026 model in the Philippines, plus the current SJDM, San Jose del Monte promo from Richard.",
f'''<section class="ph"><div class="w"><h1>Mitsubishi brochures Philippines 2026: read the PDF, get the SJDM (San Jose del Monte) promo</h1><p class="lead">Every current Mitsubishi brochure in one place. Read the official PDF here, then check the latest all-in promo for each unit.</p></div></section>
<section class="sec"><div class="w"><h2>Brochure vs. current promo</h2><p>Brochures cover features, specs, colors and variants. They do not reflect this month\'s promos, so any SRP printed in a brochure may differ from the current price and promo package. For today\'s figures, ask for the latest <b>Lowest DP</b> or <b>Lowest Monthly</b> (30% down payment, lower monthly) for your unit. Pre-qualified, subject to bank approval.</p><p class="row"><a class="btn" href="/promos/">See this month\'s promos</a> <a class="btn ghost dk" href="{MSG}" rel="noopener" data-msgr="brochures-intro">Message Richard on Messenger</a></p></div></section>
{BROCSS}<section class="sec alt"><div class="w"><div class="grid g3 bros">{cards}</div><p class="note">You can read each brochure on this site. Brochure covers and files are from Mitsubishi Motors Philippines; this independent sales page displays them and links to the official PDF.</p></div></section>''',
 ld=[{"@type":"CollectionPage","name":"Mitsubishi Brochures Philippines 2026","url":D+"/brochures/","mainEntity":{"@type":"ItemList","numberOfItems":len(BRO),"itemListElement":[{"@type":"ListItem","position":i+1,"name":f"Mitsubishi {n} brochure","url":D+f"/brochures/{k}/","image":f"{D}/assets/brochures/{k}.webp"} for i,(k,n,*_) in enumerate(BRO)]}}],
 crumbs=[("/","Home"),("/brochures/","Brochures")])
READCSS='<style>.bwrap{display:grid;gap:22px}@media(min-width:960px){.bwrap{grid-template-columns:minmax(0,1fr) 280px;align-items:start}}.bview{background:#202124;border-radius:12px;overflow:hidden}.bview iframe{display:block;width:100%;height:min(78vh,860px);border:0;background:#202124}.bnext{position:sticky;top:88px}@media(max-width:959px){.bview iframe{height:70vh}.bnext{position:static}}</style>'
for k,n,c,d,sz,ms,_ in BRO:
    pdf=_bpdf(n); view=_bview(n)
    btitle=f"Mitsubishi {n} Brochure | SJDM, San Jose del Monte"
    bdesc=f"Read the official Mitsubishi {n} brochure (PDF) for the Philippines, plus the current promo in SJDM, San Jose del Monte from Richard."
    body=(
        f'{READCSS}<section class="ph"><div class="w"><p class="kick">Official brochure · {e(c)}</p>'
        f'<h1>Mitsubishi {e(n)} official brochure in SJDM, San Jose del Monte</h1>'
        f'<p class="lead">Features, specs, colors and variants from Mitsubishi Motors Philippines. Brochure SRPs may differ from this month\'s promo.</p>'
        f'<p class="row"><a class="btn" href="/promos/#{ms}">See current promo</a> '
        f'<a class="btn ghost dk" href="/budgetcalculator/">Compute my monthly</a> '
        f'<a class="btn ghost dk" href="/test-drive/">Book a test drive</a></p>'
        f'</div></section>'
        f'<section class="sec" data-brochure-view="{e(n)}"><div class="w bwrap"><div>'
        f'<div class="bview"><iframe title="Official Mitsubishi {e(n)} brochure" src="{e(view)}" loading="lazy" allowfullscreen></iframe></div>'
        f'<p class="muted small">Official brochure from Mitsubishi Motors Philippines. Shown here so you can read it without leaving this page. This independent sales page does not host the file. Cover © Mitsubishi Motors Philippines Corporation.</p>'
        f'<p class="row"><a class="more" href="{pdf}" target="_blank" rel="noopener" data-brochure="{e(n)}">Download official brochure (PDF), {sz} →</a></p>'
        f'</div><aside class="bnext"><div class="card pad">'
        f'<p class="kick">Next step</p><h2>After you read</h2>'
        f'<p class="muted">Check this month\'s all-in promo or estimate a monthly. Pre-qualified, subject to bank approval.</p>'
        f'<p class="row"><a class="btn sm" href="/promos/#{ms}">See {e(n)} promo</a></p>'
        f'<p><a class="more" href="/cars/{ms}/">See model and SRP →</a></p>'
        f'<p><a class="more" href="/budgetcalculator/">Compute my monthly →</a></p>'
        f'<p><a class="more" href="/test-drive/">Book a test drive →</a></p>'
        f'<p><a class="more" href="/loan-assessment/">Loan Application Assessment →</a></p>'
        f'<p><a class="more" href="/brochures/">All brochures →</a></p>'
        f'</div></aside></div></section>'
    )
    page(f"/brochures/{k}/",btitle,bdesc,body,
     ld=[{"@type":"WebPage","name":f"Mitsubishi {n} official brochure","url":D+f"/brochures/{k}/","description":bdesc,"primaryImageOfPage":D+f"/assets/brochures/{k}.webp","isPartOf":{"@type":"CollectionPage","url":D+"/brochures/"},"copyrightNotice":"Brochure © Mitsubishi Motors Philippines Corporation","associatedMedia":{"@type":"DigitalDocument","name":f"Mitsubishi {n} Brochure","encodingFormat":"application/pdf","url":pdf,"copyrightHolder":{"@type":"Organization","name":"Mitsubishi Motors Philippines Corporation"}}}],
     crumbs=[("/","Home"),("/brochures/","Brochures"),(f"/brochures/{k}/",n)],
     img=f"/assets/brochures/{k}.webp")

# ---------- model pages
def MTITLE(m):
    for t in (f"Mitsubishi {m['name']} SJDM, San Jose del Monte: 2026 Promo",f"{m['name']} 2026 Promo SJDM, San Jose del Monte Bulacan",f"{m['name']} 2026 Promo | SJDM, San Jose del Monte",f"Mitsubishi {m['name']} Promo Bulacan 2026: Price & Monthly",f"{m['name']} Promo Bulacan 2026: Price & Monthly | SJDM",f"{m['name']} 2026 Price & Promo | SJDM Bulacan",f"{m['name']} 2026 Price | SJDM"):
        if len(t)<=62: return t
    return t
_MG={"xpander":[("/tips/mitsubishi-monthly-amortization-philippines/","Mitsubishi monthly amortization table"),("/guides/xpander-vs-xpander-cross-vs-destinator/","Xpander vs Xpander Cross vs Destinator")],
 "destinator":[("/tips/option-a-vs-option-b-mitsubishi-promo/","Option A vs Option B promo"),("/guides/xpander-vs-xpander-cross-vs-destinator/","Xpander vs Xpander Cross vs Destinator")],
 "xforce":[("/tips/xforce-2026-price-philippines/","Xforce 2026 price: GLX vs GLS vs GT"),("/tips/best-mitsubishi-for-sjdm-manila-commute/","Best Mitsubishi for the SJDM to Manila commute")],
 "montero-sport":[("/tips/montero-sport-vs-triton/","Montero Sport vs Triton")],"triton":[("/tips/montero-sport-vs-triton/","Montero Sport vs Triton")],
 "mirage":[("/tips/mirage-hatchback-vs-mirage-g4/","Mirage hatchback vs Mirage G4: which should you buy"),("/tips/mirage-hatchback-down-payment-monthly-sjdm/","Mirage hatchback down payment and monthly guide (SJDM)"),("/tips/mirage-hatchback-first-car-bulacan-manila-commute/","Is the Mirage a good first car for the Bulacan to Manila commute?")],
 "mirage-g4":[("/tips/mirage-hatchback-vs-mirage-g4/","Mirage hatchback vs Mirage G4: which should you buy"),("/tips/best-mitsubishi-for-sjdm-manila-commute/","Best Mitsubishi for the SJDM to Manila commute")],"l300":[("/tips/mitsubishi-monthly-amortization-philippines/","Mitsubishi monthly amortization table")],
 "versa-van":[("/tips/mitsubishi-monthly-amortization-philippines/","Mitsubishi monthly amortization table")],"outlander-phev":[("/tips/option-a-vs-option-b-mitsubishi-promo/","Option A vs Option B promo")]}
_MGC=[("/tips/mitsubishi-buying-guide-sjdm-bulacan/","Buying a Mitsubishi in SJDM, Bulacan"),("/tips/car-financing-bulacan/","Low down payment car financing in Bulacan")]
def MGUIDE(slug):
    l=_MG.get(slug,[])+_MGC
    return '<section class="sec"><div class="w"><h2>Helpful guides for Bulacan buyers</h2><ul class="links">'+"".join(f'<li><a href="{u}">{t}</a></li>' for u,t in l)+'</ul></div></section>'
EVM={k:f'<section class="sec"><div class="w"><h2>Financing guide</h2><p><a class="more" href="/{u}/">{t} →</a></p><p class="muted">How DP, term and monthly work, documents, income guide and this month\'s promo table. Also see the <a href="/mitsubishi-zero-down-payment-promo/">Mitsubishi zero down payment promo</a> guide.</p></div></section>' for k,u,t in [("mirage","tips/mirage-hatchback-down-payment-monthly-sjdm","Mirage hatchback down payment and monthly"),("mirage-g4","mirage-g4-downpayment-and-monthly","Mirage G4 downpayment and monthly"),("triton","triton-downpayment-and-monthly","Triton downpayment and monthly"),("l300","l300-monthly-installment","L300 monthly installment")]}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"wave1.py")).read())  # Wave 1-4 draft: helpers, hubs, model upgrades (WUP), new/refreshed articles
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"cars.py")).read())  # other-models plan (draft-cars)
for m in MODELS:
    vs="".join(vcard(v,m) for v in m["variants"])
    U=WUP.get(m["slug"])
    sp="".join(f"<tr><th scope='row'>{e(a)}</th><td>{e(b)}</td></tr>" for a,b in (U["specs"] if U else m["specs"]))
    rel=" · ".join(f'<a href="/cars/{x["slug"]}/">{x["name"]}</a>' for x in MODELS if x is not m)
    s0=srp_from(m)
    haspromo=any(v["promo"] for v in m["variants"])
    h1=U["h1"] if U else f"Mitsubishi {m['name']} 2026: price and promo in SJDM (San Jose del Monte), Bulacan"
    hx=U["hero_extra"] if U else ""
    page(f"/cars/{m['slug']}/",U["title"] if U else MTITLE(m),
     U["desc"] if U else f"Mitsubishi {m['name']} in SJDM, San Jose del Monte, Bulacan: {len(m['variants'])} variant{'s' if len(m['variants'])>1 else ''}"+(f", official SRP from {f(s0)}" if s0 else "")+", all-in packages with freebies.",
    f'''<section class="ph"><div class="w hgrid"><div><p class="kick">{e(m['cat'])}</p><h1>{e(h1)}</h1><p class="lead">{e(m['blurb'])}</p><p>A good fit for {e(m['who'])}.</p>{hx}{hero_cta(f"/promos/#{m['slug']}" if haspromo else "/promos/",src="model-"+m['slug'])}</div>{img(m['img'],f"Mitsubishi {m['name']}",eager=True,cls="himg")}</div></section>
{U["top"] if U else ""}<section class="sec"><div class="w"><h2>{m['name']} {"promo options per variant" if U else "variants and prices"}</h2><p class="sub">Official SRP per variant. Promo down payment and monthly options are shared on the <a href="/promos/">promos page</a>.</p><div class="grid g3">{vs}</div><p class="note">{SRPNOTE}{(" "+FRESH+".") if U else ""}</p></div></section>
{(f'<section class="sec rxs"><div class="w">'+rx_card(RXMODEL[m["slug"]],cap=f"Richard Cuagdan, your sales executive, with the Mitsubishi {e(RXCAR[RXMODEL[m['slug']]])}")+'</div></section>') if m["slug"] in RXMODEL else ""}<section class="sec alt"><div class="w split"><div><h2>Key specs</h2><table class="spec">{sp}</table><p class="muted">{"Specs according to Mitsubishi Motors Philippines." if U else "Specs summarized from Mitsubishi Motors Philippines."} Ask me for the full spec sheet of a specific variant.</p></div>
<div><h2>All-in includes</h2>{ALLIN_HTML}<h2>Freebies</h2>{FREE_HTML}<p class="muted">Freebies vary by variant; ask for details.</p></div></div></section>
{U["tail"] if U else ""}{bro_link(m['slug'])}{"" if U else EVM.get(m['slug'],'')}{MGUIDE(m['slug'])}<section class="sec"><div class="w"><h2>Compare other models</h2><p>{rel}</p></div></section>{U["after"] if U else ""}''',
    ld=offers_ld(m)+(U["ld"] if U else []), ogtype="product", img=f"/assets/img/{m['img']}.webp", og=rx_og(RXMODEL[m["slug"]]) if m["slug"] in RXMODEL else None,
    crumbs=[("/","Home"),("/cars/","Cars"),(f"/cars/{m['slug']}/",m['name'])])

# ---------- promos (gated, noindex; figures live only in JS data)
PD=[{"slug":m["slug"],"name":m["name"],"v":[{"n":v["n"],"srp":(v["promo"]["srp"] or v["srp"]),"opts":v["promo"]["opts"],"fuel":v["promo"]["fuel"]} for v in m["variants"] if v["promo"]]} for m in MODELS]
PD=[x for x in PD if x["v"]]
def _promo_cards(m):
    out=""
    for v in m["variants"]:
        if not v["promo"]: continue
        srp=v["promo"]["srp"] or v["srp"];opts=[(l,mo) for l,mo in v["promo"]["opts"] if _dpv(l)>0]
        if not opts: continue
        rows="".join(f'<li><span>{e(l)}</span><b>{f(mo)}<small>/mo</small></b></li>' for l,mo in sorted(opts,key=lambda x:_dpv(x[0])))
        fuel=f'<p class="fuel">Plus <b>{v["promo"]["fuel"]:,} fuel points</b></p>' if v["promo"]["fuel"] else ""
        out+=f'<article class="card pad pcard"><h3>{e(v["n"])}</h3><p class="srp">SRP <b>{f(srp)}</b></p><ul class="opts">{rows}</ul>{fuel}<p class="muted">60 months, all-in.</p><p class="row"><a class="btn sm" href="/loan-assessment/?unit={v["id"]}">See if you&rsquo;re Pre-Qualified in 2 minutes →</a> <a class="btn sm ghost dk" href="/budgetcalculator/?unit={v["id"]}">Compare with my own DP</a></p></article>'
    return out
PROMO_SECS="".join(f'<section class="pm" id="{m["slug"]}"><h2>{e(m["name"])}</h2><div class="grid g3">{_promo_cards(m)}</div></section>' for m in MODELS if _promo_cards(m))
import promosab as _pab
_PAB_UNITS=_pab.build(page,e,f,R,hero_cta,ALLIN_HTML,FREE_HTML,NOTE,MSG)
_pab.inject_cars(R)  # DRAFT: promos module on car pages
# /lowest-down-payment/ retired 2026-10-29: folded into /promos/ (Option A unlock); stub keeps old links/ads alive
import os as _os
_os.makedirs(R+"/lowest-down-payment",exist_ok=True)
open(R+"/lowest-down-payment/index.html","w").write('<!doctype html><html lang="en-PH"><head><meta charset="utf-8"><title>Promos | Richard Cuagdan, Mitsubishi SJDM Bulacan</title><meta name="robots" content="noindex"><link rel="canonical" href="https://www.mitsubishi-sjdm.com/promos/"><meta http-equiv="refresh" content="0; url=/promos/"><script>location.replace("/promos/"+location.search+location.hash)</script></head><body><p><a href="/promos/">Go to Promos</a></p></body></html>')
# ---------- /promos-tips/ hub retired (2026-10-29): redirect stub to the combined Guides & Tips index, written at the end of the build
# ---------- evergreen cross-links into existing articles
XL={"l300-price-philippines-2026":("l300-monthly-installment","L300 monthly installment guide"),"l300-negosyo-guide":("l300-monthly-installment","L300 monthly installment guide"),
 "l300-vs-triton-for-negosyo":("triton-downpayment-and-monthly","Triton downpayment and monthly guide"),"triton-for-business-and-farm":("triton-downpayment-and-monthly","Triton downpayment and monthly guide"),
 "triton-gx-2wd-at-first-pickup-guide":("triton-downpayment-and-monthly","Triton downpayment and monthly guide"),"zero-down-payment-car-philippines":("mitsubishi-zero-down-payment-promo","how the Mitsubishi zero down payment promo works"),
 "xpander-monthly-amortization":("mitsubishi-zero-down-payment-promo","Mitsubishi zero down payment promo guide"),"mitsubishi-dealer-bulacan":("mitsubishi-sjdm-bulacan","Mitsubishi SJDM Bulacan page"),
 "mitsubishi-test-drive-sjdm":("mitsubishi-sjdm-bulacan","Mitsubishi SJDM Bulacan page"),"mitsubishi-near-bulacan-towns":("mitsubishi-casa-bulacan","Mitsubishi casa Bulacan guide"),
 "pms-schedule-guide":("mitsubishi-casa-bulacan","Mitsubishi casa Bulacan guide"),"first-time-car-buyer-checklist":("mirage-g4-downpayment-and-monthly","Mirage G4 downpayment and monthly guide"),
 "minimum-salary-for-car-loan-philippines":("mirage-g4-downpayment-and-monthly","Mirage G4 downpayment and monthly guide")}
for _a in POSTS+TIPS:
    if _a["slug"] in XL:
        _u,_t=XL[_a["slug"]];_p=f'<p>See also: the <a href="/{_u}/">{_t}</a>.</p>\n';_i=_a["body"].rfind("<h2>Your next step</h2>")
        _a["body"]=_a["body"][:_i]+_p+_a["body"][_i:] if _i>=0 else _a["body"]+_p
# ---------- editor article store (_src/articles/*.json): edits to existing articles + new articles from /update/. Drafts (_src/articles/drafts/) are never loaded.
import articles as _ast
from loanguide import OLD_SLUG as _ZO0
_AST=_ast.apply({"guides":GUIDES,"tips":TIPS,"blog":POSTS},set(PAGES)|{"/guides/ofw-car-buying-guide/",f"/blog/{_ZO0}/"})
_ast.process_uploads(R); _ast.remove_unpublished(R,_AST)
ART_EXPORT=[]  # every article as rendered, for the editor's Articles tab (/update/articles.json)
# ---------- guides / blog
GT_ALL=[]  # (url,title,desc,date) of every article for the combined /tips/ index
def articles(base,items,label,title=None,desc=None,intro=None):
    # per-type index pages retired: /tips/ is the single combined index; /blog/ and /guides/ become redirect stubs
    label=GT_EN
    for a in items:
        GT_ALL.append((f"/{base}/{a['slug']}/",a["title"],a["desc"],a["date"]))
    for a in items:
        ld=[{"@type":"Article","headline":a["title"],"description":a["desc"],"datePublished":a["date"],"dateModified":(max(a["date"],PROMO_UPDATED) if PROMO_LABEL in str(a.get("body",""))+str(a.get("desc",""))+str(a.get("title",""))+str(a.get("faq","")) else a["date"]),"author":{"@id":D+"/#richard"},"publisher":{"@id":D+"/#dealer"},"mainEntityOfPage":D+f"/{base}/{a['slug']}/","image":D+f"/assets/img/{a['img']}.webp"}]
        if a.get("lang"): ld[0]["inLanguage"]={"tl":"fil-PH","en":"en-PH"}[a["lang"]]
        if a.get("by"):
            ld[0]["author"]={"@type":"Person","@id":D+"/#richard","name":"Richard Cuagdan","jobTitle":a["by"],"url":D+"/about/"}
        body=a["body"]
        for key,k,alt in FIGS.get(a["slug"],[]) if base!="guides" and not a.get("_ovbody") else []:
            w,h=ILLS[k];tag=f'<figure class="fig"><img src="/assets/img/ill/{k}.webp" alt="{e(alt)}" width="{w}" height="{h}" loading="lazy" decoding="async"></figure>\n'
            i=body.find("<h2>"+key);assert i>=0,(a["slug"],key);body=body[:i]+tag+body[i:]
        top=f'<div class="box ans"><p><b>Quick answer:</b> {e(a["answer"])}</p></div>' if a.get("answer") else ""
        fq=""
        if a.get("faq"):
            ld.append({"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":x}} for q,x in a["faq"]]})
            fq=(W_FAQH(a["faq"]) if a.get("w1") else '<h2>Frequently asked questions</h2>'+"".join(f'<h3>{e(q)}</h3><p>{e(x)}</p>' for q,x in a["faq"]))
        others="".join(f'<li><a href="{u}">{e(t)}</a></li>' for u,t in a["more"]) if a.get("more") else "".join(f'<li><a href="/{base}/{b["slug"]}/">{e(b["title"])}</a></li>' for b in items if b is not a)
        if a.get("w1"): ld[0]["dateModified"]=a.get("mod",a["date"])
        if a.get("updated"): ld[0]["dateModified"]=max(a["updated"],a["date"])
        _ptitle=a.get("seo") or (a["title"]+" | Richard Cuagdan, Mitsubishi SJDM Bulacan" if len(a["title"])<=27 else a["title"])
        ART_EXPORT.append({"base":base,"slug":a["slug"],"url":f"/{base}/{a['slug']}/","title":a["title"],"seo":a.get("seo",""),"page_title":_ptitle,"desc":a["desc"],"img":a["img"],"alt":a.get("alt",""),"date":a["date"],"updated":a.get("updated",""),"body":body,"lock":_ast.body_lock_reason(body),"promo":PROMO_LABEL in body,"store":a.get("_store","")})
        page(f"/{base}/{a['slug']}/",a.get("seo") or (a["title"]+" | Richard Cuagdan, Mitsubishi SJDM Bulacan" if len(a["title"])<=27 else a["title"]),a["desc"],
        f'''<article class="art"><div class="w nar"><header><p class="kick">{e(label)}</p><h1>{e(a["title"])}</h1><p class="muted">By <a href="/about/">Richard Cuagdan</a>, {a.get("by","Car Sales Executive")} · <time datetime="{a["date"]}">{a["date"]}</time></p></header>
{img(a["img"],a["alt"],eager=True,cls="aimg")}
{top}
{body}
{rx_bio(rx_pick(a["slug"]),a.get("lang")=="tl")}
{'' if a.get("no_finance_cta") else LACTA}
{fq}{a.get("after","")}
<aside class="box"><h2 class="h3">More guides &amp; tips</h2><ul class="links">{others}</ul><p><a class="more" href="{GT}">See all guides &amp; tips →</a></p></aside></div></article>''',ld=ld,ogtype="article",img=f"/assets/img/{a['img']}.webp",
        crumbs=(a["crumbs"]+[(f"/{base}/{a['slug']}/",a["title"])]) if a.get("crumbs") else [("/","Home"),(GT,GT_EN),(f"/{base}/{a['slug']}/",a["title"])],
        cta=not a.get("no_finance_cta"))
articles("guides",GUIDES,"Guides","Car Buying Guides | Richard Cuagdan, Mitsubishi SJDM Bulacan",
 "Plain-language guides to buying a car in the Philippines: how financing works, loan documents, Zero DP vs low DP, OFW buying and all-in packages.",
 "Practical, plain-language guides to help you plan your purchase before you visit the showroom.")
if TIPS: articles("tips",TIPS,"Tips","Car Tips & Checklists | Mitsubishi by Richard Cuagdan",
 "Quick, save-worthy checklists for Filipino drivers: road trips, fuel saving, LTO rules, weather car care and first-car buying.",
 "Short, practical checklists you can save before your next drive or car purchase.")
articles("blog",POSTS,"Blog","Blog | Richard Cuagdan, Mitsubishi SJDM Bulacan",
 "Notes from the showroom floor with Richard Cuagdan in San Jose del Monte: monthly promo roundups, model comparisons and buying tips.",
 "Promo roundups, model comparisons and buying tips from the showroom floor.")

# ---------- about
page("/about/","Richard Cuagdan, Mitsubishi Sales Executive in SJDM, Bulacan",
 "Richard Dennis Cuagdan is a an authorized Mitsubishi Sales Executive in San Jose del Monte, Bulacan, helping employed buyers, business owners and OFW families.",
f'''<section class="ph"><div class="w"><h1>About Richard Dennis Cuagdan</h1><p class="lead">Authorized Mitsubishi Sales Executive, San Jose del Monte, Bulacan</p></div></section>
<section class="sec"><div class="w nar">
{rx_card("destinator",eager=True)}
<p>I'm Richard Dennis Cuagdan, an authorized Mitsubishi sales executive in San Jose del Monte, Bulacan.</p>
<!-- PLACEHOLDER: years of experience goes here (e.g. "I've been helping car buyers for X years.") -->
<p>Most of the people I work with fall into three groups: employed buyers looking for a monthly that fits their salary, business owners who need a dependable vehicle for work, and OFWs and their families who are buying from abroad or for loved ones at home. Each situation has different paperwork and different priorities, and I take time to understand yours before recommending a unit.</p>
<h2>How I work</h2>
<ul class="ticks"><li>I explain the SRP, down payment and monthly together so you can decide with complete numbers.</li><li>I tell you which documents your bank application needs and help you complete them.</li><li>I stay your single point of contact from inquiry to release.</li><li>I'm reachable on Messenger, including for clients in other time zones.</li></ul>
<h2>Good to know</h2>
<p>This is my personal sales website. It is not the official website of Mitsubishi Motors Philippines Corporation. Promo figures here are dealership offers and are always subject to bank approval.</p>
<p class="row"><a class="btn" href="{MSG}" rel="noopener">Message me</a> <a class="btn ghost dk" href="{FB}" target="_blank" rel="noopener">Follow us on Facebook</a> <a class="btn ghost dk" href="/contact/">Contact and showroom</a></p>
<p>Call or text me: <a href="tel:{TEL}">{TELD}</a>. Message me for showroom visits and directions.</p>
</div></section>''', ld=[{"@type":"ProfilePage","mainEntity":{"@id":D+"/#richard"}}], crumbs=[("/","Home"),("/about/","About")], og=rx_og("mirage"))

# ---------- apply: Official Application Form, see _src/applyform.py (exec'd after loanapp.py)

# ---------- test drive
TDU=[{"id":v["id"],"m":m["slug"],"model":m["name"],"n":v["n"],"srp":srp_txt(v),"img":v["img"]} for m in MODELS for v in m["variants"]]
rows_td="".join(f'''<div class="tdrow"><h3>{e(m["name"])}</h3><div class="tdtrack" role="radiogroup" aria-label="{e(m["name"])} variants">'''+"".join(f'''<button type="button" class="tdc" role="radio" aria-checked="false" data-id="{v["id"]}">{img(v["img"],"Mitsubishi "+v["n"])}<span class="tdn">{e(v["n"])}</span><span class="tds">SRP {srp_txt(v)}</span></button>''' for v in m["variants"])+'</div></div>' for m in MODELS)
TIMES=[("08:00","8:00 AM"),("09:00","9:00 AM"),("10:00","10:00 AM"),("11:00","11:00 AM"),("13:00","1:00 PM"),("14:00","2:00 PM"),("15:00","3:00 PM"),("16:00","4:00 PM")]
page("/test-drive/","Book a Mitsubishi Test Drive in SJDM, Bulacan | Richard",
 "Book a Mitsubishi test drive with Richard Cuagdan in San Jose del Monte, Bulacan. Pick your unit, choose a date and time from Monday to Saturday, and Richard will confirm.",
f'''<section class="ph"><div class="w"><h1>Book a test drive</h1><p class="lead">Choose a unit, pick a schedule, and I'll have it ready for you with Richard Cuagdan in San Jose del Monte.</p></div></section>
<section class="sec"><div class="w">
<ol class="tdsteps" aria-label="Progress"><li id="st1" class="on">1. Choose a unit</li><li id="st2">2. Your schedule</li><li id="st3">3. Confirmed</li></ol>
<div id="s1"><h2>Which Mitsubishi would you like to drive?</h2><p class="sub">Swipe each row to see every variant. SRP shown; ask me for this month's promo.</p>{rows_td}
<div id="go1" class="tdgo" hidden><button class="btn" type="button" id="next1">Test drive this unit</button></div></div>
<div id="s2" hidden>
<div class="tdsel card"><img id="selimg" src="" alt="" width="640" height="427"><div class="pad"><p class="kick">Your unit</p><h2 class="h3" id="selname"></h2><p class="muted" id="selsrp"></p><div id="chips" class="chips" role="radiogroup" aria-label="Choose a variant" hidden></div><p><a href="#" id="chg">Change unit</a></p></div></div>
<div class="card pad formc"><h2 class="h3">Your schedule and details</h2>
<form id="tf" novalidate>
<div class="fld"><label for="name">Full name *</label><input id="name" autocomplete="name" required><p class="er" id="e_name" hidden>Please enter your name.</p></div>
<div class="fld"><label for="mobile">Mobile number *</label><input id="mobile" type="tel" inputmode="tel" autocomplete="tel" placeholder="09XX XXX XXXX" required><p class="er" id="e_mobile" hidden>Enter a valid PH mobile number (09XXXXXXXXX or +639XXXXXXXXX).</p></div>
<div class="fld"><label for="email">Email (optional)</label><input id="email" type="email" autocomplete="email"><p class="er" id="e_email" hidden>Please check your email address.</p></div>
<div class="fld"><label for="date">Preferred date *</label><input id="date" type="date" required><p class="muted" style="margin:6px 0 0">Monday to Saturday only, from tomorrow up to 60 days ahead.</p><p class="er" id="e_date" hidden>Please choose a Monday to Saturday date within the next 60 days (no Sundays).</p></div>
<div class="fld"><label for="time">Preferred time *</label><select id="time" required><option value="">Select a time</option>{"".join(f'<option value="{a}">{b}</option>' for a,b in TIMES)}</select><p class="er" id="e_time" hidden>Please choose a time slot.</p></div>
<div class="fld"><p class="fl">Location</p><p><b>Richard Cuagdan, Mitsubishi SJDM</b><br>San Jose del Monte, Bulacan<br><span class="muted">Showroom hours: {HOURS}</span></p></div>
<div class="fld"><label for="notes">Notes (optional)</label><textarea id="notes" rows="3" maxlength="1000" placeholder="e.g. preferred color, number of passengers joining"></textarea></div>
<label class="chk"><input type="checkbox" id="lic" required> <span>I have a valid driver's license and will bring it to the test drive.</span></label><p class="er" id="e_lic" hidden>A valid driver's license is required for the test drive.</p>
{CONSENT}
<button class="btn" type="submit" id="tb">Book my test drive</button>
</form></div></div>
<div id="s3" hidden><div class="card tdsel"><img id="cimg" src="" alt="" width="640" height="427"><div class="pad">
<p class="kick">Test drive request received</p><h2 id="cname"></h2>
<p><b id="cwhen"></b><br>Mitsubishi SJDM, San Jose del Monte, Bulacan</p>
<p>Richard will message you to confirm your schedule. Please bring your valid driver's license.</p>
<p>Reference: <b id="cref"></b></p>
<p class="row"><a class="btn" id="gcal" href="#" target="_blank" rel="noopener">Add to Google Calendar</a> <a class="btn ghost dk" href="{MSG}" rel="noopener" data-msgr="testdrive-confirmed">Message Richard on Messenger</a></p></div></div></div>
</div></section>
<script src="/assets/lead.js" defer></script>
<script type="application/json" id="tdu">{json.dumps(TDU,ensure_ascii=False)}</script>
<script>
document.addEventListener('DOMContentLoaded',function(){{
var $=function(i){{return document.getElementById(i)}},U=JSON.parse($('tdu').textContent),sel=null;
var TL={json.dumps(dict(TIMES))};
function step(n){{[1,2,3].forEach(function(i){{$('s'+i).hidden=i!==n;$('st'+i).className=i<=n?'on':''}});window.scrollTo(0,0)}}
function pick(id,scroll){{sel=U.filter(function(u){{return u.id===id}})[0];if(!sel)return;
 document.querySelectorAll('.tdc').forEach(function(c){{var on=c.dataset.id===id;c.classList.toggle('sel',on);c.setAttribute('aria-checked',on)}});
 var c=document.querySelector('.tdc[data-id="'+id+'"]'),t=c.parentElement,g=$('go1');t.parentElement.appendChild(g);g.hidden=false;$('next1').textContent='Test drive this unit: '+sel.n;
 if(scroll){{t.scrollTo({{left:Math.max(0,c.offsetLeft-(t.clientWidth-c.offsetWidth)/2),behavior:'smooth'}});setTimeout(function(){{g.scrollIntoView({{block:'nearest',behavior:'smooth'}})}},250)}}}}
function toStep2(){{$('selimg').src='/assets/img/'+sel.img+'.webp';$('selimg').alt='Mitsubishi '+sel.n;$('selname').textContent=sel.n;$('selsrp').textContent='SRP '+sel.srp;step(2)}}
document.querySelectorAll('.tdc').forEach(function(c){{c.addEventListener('click',function(){{pick(c.dataset.id,true)}})}});
$('next1').addEventListener('click',function(){{if(sel)toStep2()}});
$('chg').addEventListener('click',function(e){{e.preventDefault();$('chips').hidden=true;step(1);var c=document.querySelector('.tdc.sel');if(c)c.scrollIntoView({{block:'center'}})}});
function ymd(d){{return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')}}
var t0=new Date();t0.setHours(0,0,0,0);var mn=new Date(t0);mn.setDate(mn.getDate()+1);var mx=new Date(t0);mx.setDate(mx.getDate()+60);
if(mn.getDay()===0)mn.setDate(mn.getDate()+1);
$('date').min=ymd(mn);$('date').max=ymd(mx);
function badDate(v){{if(!v)return true;var p=v.split('-'),d=new Date(+p[0],p[1]-1,+p[2]);return d.getDay()===0||d<mn||d>mx}}
$('date').addEventListener('change',function(){{Lead.err('date',badDate(this.value))}});
var q=new URLSearchParams(location.search).get('unit');if(q==='xpander-cross')q='xcross';
if(q){{var k=q.replace(/[^a-z0-9-]/gi,''),ex=U.filter(function(u){{return u.id===k}})[0],ms=U.filter(function(u){{return u.m===k}});
 if(ex){{pick(ex.id,false);toStep2()}}
 else if(ms.length){{pick(ms[0].id,false);toStep2();if(ms.length>1){{var ch=$('chips');
  ch.innerHTML=ms.map(function(u){{return '<button type="button" class="chip" role="radio" data-id="'+u.id+'">'+u.n.replace(u.model+' ','')+'</button>'}}).join('');ch.hidden=false;
  var mark=function(){{ch.querySelectorAll('.chip').forEach(function(c){{var on=c.dataset.id===sel.id;c.classList.toggle('on',on);c.setAttribute('aria-checked',on)}})}};mark();
  ch.querySelectorAll('.chip').forEach(function(c){{c.addEventListener('click',function(){{pick(c.dataset.id,false);toStep2();mark()}})}})}}}}}}
$('tf').addEventListener('submit',function(ev){{ev.preventDefault();
 var v=function(i){{return $(i).value.trim()}},em=v('email'),mob=v('mobile').replace(/[\\s()-]/g,'');
 var bad=[Lead.err('name',v('name').length<2),Lead.err('mobile',!/^(09\\d{{9}}|\\+639\\d{{9}})$/.test(mob)),Lead.err('email',!!em&&!/^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$/.test(em)),Lead.err('date',badDate(v('date'))),Lead.err('time',!v('time')),Lead.err('lic',!$('lic').checked),Lead.err('consent',!$('consent').checked)];
 if(bad.some(Boolean)){{var x=document.querySelector('#s2 .er:not([hidden])');if(x)x.scrollIntoView({{block:'center'}});return}}
 var b=$('tb');b.disabled=true;b.textContent='Booking...';
 var dt=v('date'),tm=v('time'),tl=TL[tm];
 var L=Lead.base('test_drive');L.name=v('name');L.mobile=mob;L.chosenUnit=sel.n;L.unitParam=sel.id;L.location='Mitsubishi SJDM, San Jose del Monte, Bulacan';
 L.timeline='TD '+dt+' '+tl;L.usage=['Driver\\'s license: yes',em?'Email: '+em:'',v('notes')?'Notes: '+v('notes'):''].filter(Boolean).join(' | ');
 Lead.send(L).then(function(){{
  if(!Lead.skipped()){{try{{if(typeof window.fbq==='function')window.fbq('track','Schedule',{{content_name:sel.n}})}}catch(_){{}}
  try{{if(typeof window.gtag==='function')window.gtag('event','book_test_drive',{{unit:sel.n,date:dt}})}}catch(_){{}}}}
  var s=dt.replace(/-/g,'')+'T'+tm.replace(':','')+'00',h=String(+tm.slice(0,2)+1).padStart(2,'0'),en=dt.replace(/-/g,'')+'T'+h+tm.slice(3)+'00';
  var g='https://calendar.google.com/calendar/render?action=TEMPLATE&text='+encodeURIComponent('Mitsubishi test drive: '+sel.n)+'&dates='+s+'/'+en+'&ctz=Asia/Manila&location='+encodeURIComponent('Mitsubishi SJDM, San Jose del Monte, Bulacan')+'&details='+encodeURIComponent('Test drive with Richard Cuagdan. Bring your valid driver\\'s license. Ref: '+L.leadId+'. Messenger: https://m.me/504759566043148');
  $('gcal').href=g;$('cimg').src='/assets/img/'+sel.img+'.webp';$('cimg').alt='Mitsubishi '+sel.n;$('cname').textContent=sel.n;
  var p=dt.split('-');$('cwhen').textContent=new Date(+p[0],p[1]-1,+p[2]).toLocaleDateString('en-PH',{{weekday:'long',year:'numeric',month:'long',day:'numeric'}})+', '+tl;
  $('cref').textContent=L.leadId;step(3)}});
}});
}});
</script>''', crumbs=[("/","Home"),("/test-drive/","Book a Test Drive")])

# ---------- contact
page("/contact/","Contact Richard Cuagdan, Mitsubishi Sales Executive SJDM",
 "Message Richard Cuagdan on Messenger or arrange a showroom visit with Richard Cuagdan in San Jose del Monte, Bulacan, Monday to Saturday, 8 AM to 5 PM.",
f'''<section class="ph"><div class="w"><h1>Contact</h1><p class="lead">The quickest way to reach me is Messenger. I reply personally.</p>{rx_card("xforce",eager=True)}</div></section>
<section class="sec"><div class="w grid g3">
<div class="card pad"><h2 class="h3">Messenger</h2><p>Send me a message any time about units, promos, your application or a showroom visit. I'll reply as soon as I can.</p><p><a class="btn" href="{MSG}" rel="noopener" data-msgr="contact-card">Message Richard on Messenger</a></p></div>
<div class="card pad"><h2 class="h3">Facebook</h2><p>Follow the page for new arrivals, promos and updates.</p><p><a class="btn ghost dk" href="{FB}" target="_blank" rel="noopener">Follow us on Facebook</a></p></div>
<div class="card pad"><h2 class="h3">Call or text</h2><p>Mobile: <a href="tel:{TEL}">{TELD}</a></p><p><a class="btn" href="tel:{TEL}">Call {TELD}</a></p></div>
<div class="card pad"><h2 class="h3">Showroom visits</h2><p>Serving San Jose del Monte (SJDM), Bulacan and Quezon City.</p><p><a href="{MSG}" rel="noopener">Message me for the showroom location and directions</a></p><p>{HOURS}</p></div>
<div class="card pad"><h2 class="h3">Apply online</h2><p>Send your details and preferred unit, and I'll get back to you with the latest promo.</p><p><a class="btn" href="/apply/">Apply Now</a></p></div>
<div class="card pad"><h2 class="h3">Compute first</h2><p>See your all-in monthly options before you visit.</p><p><a class="btn ghost" href="/budgetcalculator/">Compute my monthly</a></p></div>
</div></section>
<section class="sec"><div class="w"><h2>Visiting the showroom</h2><p>I serve buyers in San Jose del Monte (SJDM), Bulacan and Quezon City. Message or call me before you come so I can send directions and have your preferred unit ready for viewing or a test drive.</p><p class="row"><a class="btn" href="{MSG}" rel="noopener">Message Richard on Messenger</a> <a class="btn ghost dk" href="tel:{TEL}">Call {TELD}</a></p></div></section>''', ld=[{"@type":"ContactPage","about":{"@id":D+"/#dealer"}}], crumbs=[("/","Home"),("/contact/","Contact")], og=rx_og("xforce"))
# ---------- inquiry confirmation (noindex; "Inquire this promo" redirects here after a successful send)
_ty_note=f'<p class="ty-note">{e(OFFICE_NOTE)}</p>' if OFFICE_NOTE else ""
page("/thank-you/","Thanks, your inquiry was sent | SJDM, San Jose del Monte",
 "Your inquiry was sent. Other ways to reach Richard Cuagdan in San Jose del Monte (SJDM), Bulacan.",
f'''<style>
html[data-lang=tl] .ty .en,html:not([data-lang=tl]) .ty .tl{{display:none!important}}
.ty-lang{{display:flex;gap:8px;margin:0 0 16px}}
.ty-lang button{{background:none;border:1px solid #52525b;color:inherit;border-radius:999px;padding:8px 14px;min-height:40px;font:inherit;font-size:14px;cursor:pointer}}
html[data-lang=tl] .ty-lang [data-setlang=tl],html:not([data-lang=tl]) .ty-lang [data-setlang=en]{{background:#0b0b0c;color:#fff}}
.ty .lead{{font-size:18px;max-width:34em}}
.ty-about{{font-size:18px;margin:0 0 1em}}
.ty-ways{{list-style:none;padding:0;margin:0 0 1.6em;display:grid;gap:12px}}
@media(min-width:640px){{.ty-ways{{grid-template-columns:1fr 1fr}}}}
.ty-ways a{{display:flex;align-items:flex-start;flex-direction:column;gap:2px;padding:16px 18px;min-height:56px;border:1px solid var(--ln);border-radius:12px;text-decoration:none;color:var(--ink);background:#fff}}
.ty-ways a:hover{{border-color:var(--ink)}}
.ty-ways b{{font-size:16px}}
.ty-ways a>span{{color:var(--mu);font-size:14px;font-weight:400}}
.ty-visit{{margin:0 0 8px}}
.ty-home{{margin:28px 0 0;font-size:18px}}
.ty-home a{{font-weight:700}}
</style>
<section class="ph"><div class="w ty">
<div class="ty-lang" role="group" aria-label="Language / Wika"><button type="button" data-setlang="en">English</button><button type="button" data-setlang="tl">Taglish</button></div>
<h1><span class="en">Thanks! Your inquiry was sent.</span><span class="tl">Salamat! Naipadala na ang inquiry mo.</span></h1>
<p class="ty-about" id="ty-about" hidden>
 <span class="en">Your inquiry about <b id="ty-unit-en"></b> was sent.</span>
 <span class="tl">Naipadala na ang inquiry mo tungkol sa <b id="ty-unit-tl"></b>.</span>
</p>
<p class="lead"><span class="en">Richard received your details and will follow up with you.</span><span class="tl">Natanggap ni Richard ang details mo at magfo-follow up siya sa iyo.</span></p>
</div></section>
<section class="sec"><div class="w ty nar">
<h2><span class="en">Other ways to reach Richard</span><span class="tl">Iba pang paraan para makontak si Richard</span></h2>
<ul class="ty-ways">
<li><a href="tel:{TEL}"><b><span class="en">Call</span><span class="tl">Tawag</span></b><span>{e(TELD)}</span></a></li>
<li><a href="sms:{TEL}"><b><span class="en">Text / SMS</span><span class="tl">Text / SMS</span></b><span>{e(TELD)}</span></a></li>
<li><a href="{MSG}" rel="noopener" data-msgr="thank-you"><b>Messenger</b><span><span class="en">Send Richard a message</span><span class="tl">Mag-message kay Richard</span></span></a></li>
<li><a href="{FB}" target="_blank" rel="noopener"><b>Facebook</b><span><span class="en">Richard&rsquo;s Facebook page</span><span class="tl">Facebook page ni Richard</span></span></a></li>
<li><a href="mailto:{e(EMAIL)}"><b>Email</b><span>{e(EMAIL)}</span></a></li>
</ul>
<h3 class="h3"><span class="en">Showroom visits</span><span class="tl">Pagbisita sa showroom</span></h3>
<p class="ty-visit">{e(SERVICE_AREA)}</p>
<p><b><span class="en">Showroom hours</span><span class="tl">Oras ng showroom</span>:</b> {e(HOURS)}</p>
{_ty_note}
<p class="ty-home"><a href="/"><span class="en">Back to home</span><span class="tl">Bumalik sa home</span></a></p>
</div></section>
<script>
(function(){{
 try{{var l=localStorage.getItem("site_lang");if(l==="tl"||l==="en")document.documentElement.setAttribute("data-lang",l)}}catch(_){{}}
 document.querySelectorAll("[data-setlang]").forEach(function(b){{b.addEventListener("click",function(){{var l=b.getAttribute("data-setlang")==="tl"?"tl":"en";document.documentElement.setAttribute("data-lang",l);try{{localStorage.setItem("site_lang",l)}}catch(_){{}}}})}});
 var raw=(new URLSearchParams(location.search).get("unit")||"").replace(/\\s+/g," ").trim().slice(0,80);
 if(!/^[\\w][\\w\\s./()+\\-,&]*$/.test(raw)) raw="";
 if(raw){{
  var en=document.getElementById("ty-unit-en"),tl=document.getElementById("ty-unit-tl"),box=document.getElementById("ty-about");
  if(en)en.textContent=raw;if(tl)tl.textContent=raw;if(box)box.hidden=false;
 }}
}})();
</script>
<script>window.GADS_CONV={json.dumps({"id":GADS_ID,"label":GADS_LABEL} if (GADS_ID and GADS_LABEL) else {})};</script>
<script src="/assets/lead.js?v={__import__("hashlib").md5(open(R+"/assets/lead.js","rb").read()).hexdigest()[:8]}" defer></script><script src="/assets/thanks.js?v={__import__("hashlib").md5(open(R+"/assets/thanks.js","rb").read()).hexdigest()[:8]}" defer></script>
''', noindex=True, cta=False, crumbs=[("/","Home"),("/thank-you/","Thank you")])


# ---------- calculator (replaces the old budget-fit page; old copy kept in git history and /workspace/loanapp/budgetcalculator-old-20261029.html)
CALC_FAQ=[("How do I compute a brand new car installment in the Philippines?","Subtract the down payment from the SRP, apply the bank's add-on rate for your term, then divide by the number of months. The calculator does this for you; figures are estimates."),
 ("What is a typical car loan term?","Common terms run from 1 to 5 years. A longer term lowers the monthly but raises the total you pay."),
 ("Is the monthly from the calculator final?","No. It is an estimate. Your bank sets the final rate and terms; results are Pre-qualified, subject to bank approval."),
 ("What do I need to apply for a car loan?","Valid IDs, proof of billing and proof of income. See the car loan requirements guide for the full list per employment type."),
 ("How do I send my computation to Richard?","After computing, fill in the short form under your result, or message Richard on Messenger with your model, down payment and term.")]
_ct="Car Loan Calculator Philippines: Mitsubishi Monthly";_cd="Compute your Mitsubishi monthly by model, down payment and term. Figures are estimates; pre-qualified, subject to bank approval. From San Jose del Monte."
C_chk(_ct,_cd,"calc")
page("/budgetcalculator/",_ct,_cd,
f'''<section class="ph calcph"><div class="w"><h1>Car Loan Calculator Philippines (Mitsubishi, SJDM)</h1><p class="lead">Choose a Mitsubishi, a down payment and a term to see an estimated monthly, plus the official promo for the same unit when there is one.</p></div></section>
<section class="sec" id="calc"><div class="w">{CALC("budgetcalculator")}<div class="box calres"><p><b>{MSQ}.</b> Estimates only; the bank confirms the final rate and monthly.</p><p class="row">{W_msg("calculator","result",cls="btn sm",label="Send my computation to Richard")} {W_pq("calculator","result",cls="btn sm ghost dk",label="Pre-qualify")}</p></div></div></section>
<section class="sec alt"><div class="w nar"><h2>How the computation works</h2><ol class="steps"><li><h3>Amount financed</h3><p>SRP minus your down payment (DP).</p></li><li><h3>Add-on interest</h3><p>The bank applies an add-on rate that depends on the term; longer terms carry a higher total rate.</p></li><li><h3>Monthly</h3><p>Amount financed plus interest, divided by the number of months. Promo packages may bundle registration and insurance (all-in).</p></li></ol>
<p>Next: check the <a href="/guides/car-loan-requirements/">car loan requirements</a>, read <a href="/guides/how-car-financing-works-philippines/">how car financing works</a>, see the <a href="/mitsubishi-price-list-philippines/">Mitsubishi price list</a>, or <a href="/loan-assessment/?src=calculator-howto">pre-qualify in 2 minutes</a>.</p></div></section>
<section class="sec"><div class="w nar">{W_FAQH(CALC_FAQ)}{W_LOCAL}</div></section>
<script>(function(){{var q=new URLSearchParams(location.search);if(q.get("m")&&!q.get("unit")){{q.set("unit",q.get("m"));history.replaceState(null,"","?"+q.toString()+location.hash)}}}})();</script>
<script src="/assets/lead.js?v={__import__("hashlib").md5(open(R+"/assets/lead.js","rb").read()).hexdigest()[:8]}" defer></script>{W_vc("calculator","calculator")}{W_sbar("calculator","Car loan calculator")}''', ld=[{"@type":"WebApplication","name":"Car Loan Calculator Philippines (Mitsubishi)","url":D+"/budgetcalculator/","applicationCategory":"FinanceApplication","operatingSystem":"Any","offers":{"@type":"Offer","price":0,"priceCurrency":"PHP"}},W_FAQLD(CALC_FAQ)], crumbs=[("/","Home"),("/budgetcalculator/","Car loan calculator")])
C_PATHS.append("/budgetcalculator/")
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"landing.py")).read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"loanapp.py")).read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"applyform.py")).read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"statuspage.py")).read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"card.py")).read())
# ---------- GUIDES & TIPS: one combined index of every article (blog, guides, tips, evergreen landing guides), newest first. No promos page here.
for _p,_a in LAND_PATHS: GT_ALL.append((_p,_a["title"],_a["desc"],PROMO_UPDATED))
import datetime as _dt
def _gtd(d): return _dt.date.fromisoformat(d).strftime("%B %-d, %Y")
_GTL=sorted(GT_ALL,key=lambda x:(x[3],x[1]),reverse=True)
_gtl="".join(f'<li class="card pad"><h2 class="h3"><a href="{u}">{e(t)}</a></h2><p>{e(d)}</p><p class="muted"><time datetime="{dt}">{_gtd(dt)}</time></p></li>' for u,t,d,dt in _GTL)
page(GT,"Mitsubishi Car Buying Guides & Tips for SJDM, Bulacan",
 "Every car-buying guide, financing explainer, model comparison and driving tip from Richard Cuagdan, authorized Mitsubishi sales executive, SJDM, newest first.",
 f'''<section class="ph"><div class="w"><h1>Guides &amp; Tips</h1><p class="lead">Every guide, blog post and tip in one place, newest first: financing, loan requirements, model comparisons, car care and driving checklists.</p></div></section>
<section class="sec"><div class="w"><ul class="grid g2 plain gtl">{_gtl}</ul></div></section>''',
 ld=[{"@type":"CollectionPage","name":"Guides & Tips","url":D+GT,"hasPart":[{"@type":"Article","headline":t,"url":D+u,"datePublished":dt} for u,t,d,dt in _GTL]}],
 crumbs=[("/","Home"),(GT,GT_EN)])
# old indexes -> redirect stubs (GitHub Pages has no server redirects): meta refresh + canonical + JS replace
for _old,_nm in (("/blog/","Blog"),("/guides/","Guides"),("/promos-tips/","Promos & Tips")):
    os.makedirs(R+_old,exist_ok=True)
    open(R+_old+"index.html","w").write(f'<!doctype html><html lang="en-PH"><head><meta charset="utf-8"><title>Moved: Guides &amp; Tips</title><link rel="canonical" href="{D}{GT}"><meta name="robots" content="noindex,follow"><meta http-equiv="refresh" content="0; url={GT}"><script>location.replace("{GT}"+location.search+location.hash)</script></head><body><p>{e(_nm)} has moved to <a href="{GT}">Guides &amp; Tips</a>.</p></body></html>\n')
# ---------- OFW guide merge: redirect old URL
os.makedirs(R+"/guides/ofw-car-buying-guide",exist_ok=True)
open(R+"/guides/ofw-car-buying-guide/index.html","w").write('<!doctype html><html lang="en-PH"><head><meta charset="utf-8"><title>Moved: OFW Car Loan Guide</title><link rel="canonical" href="'+D+'/blog/ofw-car-buying-guide/"><meta name="robots" content="noindex,follow"><meta http-equiv="refresh" content="0; url=/blog/ofw-car-buying-guide/"></head><body><p>This guide has moved to <a href="/blog/ofw-car-buying-guide/">the OFW car loan guide</a>.</p></body></html>\n')
# ---------- Xpander Cross merged into the Xpander (Richard 2026-11-15): one model, Cross is a variant. Old model URL -> redirect stub
os.makedirs(R+"/cars/xpander-cross",exist_ok=True)
open(R+"/cars/xpander-cross/index.html","w").write('<!doctype html><html lang="en-PH"><head><meta charset="utf-8"><title>Moved: Mitsubishi Xpander (Xpander Cross variant)</title><link rel="canonical" href="'+D+'/cars/xpander/"><meta name="robots" content="noindex,follow"><meta http-equiv="refresh" content="0; url=/cars/xpander/#variants"><script>location.replace("/cars/xpander/"+location.search+(location.hash||"#variants"))</script></head><body><p>The Xpander Cross is now listed as a variant on the <a href="/cars/xpander/#variants">Mitsubishi Xpander</a> page.</p></body></html>\n')
# ---------- /preview-loan/ retired: redirect stub to the live assessment
os.makedirs(R+"/preview-loan",exist_ok=True)
open(R+"/preview-loan/index.html","w").write('<!doctype html><html lang="en-PH"><head><meta charset="utf-8"><title>Moved: AI Car Loan Application Assessment</title><link rel="canonical" href="'+D+'/loan-assessment/"><meta name="robots" content="noindex,follow"><meta http-equiv="refresh" content="0; url=/loan-assessment/"><script>location.replace("/loan-assessment/"+location.search)</script></head><body><p>Moved to <a href="/loan-assessment/">the AI Car Loan Application Assessment</a>.</p></body></html>\n')
# ---------- 404
page("/__404/","Page not found | Richard Cuagdan, Mitsubishi SJDM Bulacan","The page you were looking for could not be found.",
 '<section class="ph"><div class="w"><h1>Page not found</h1><p class="lead">That page doesn\'t exist or has moved.</p><p class="row"><a class="btn" href="/">Go to Home</a> <a class="btn ghost" href="/cars/">Browse cars</a></p></div></section>',noindex=True)
s=open(R+"/__404/index.html").read().replace('<link rel="canonical" href="https://www.mitsubishi-sjdm.com/__404/">\n','').replace('<meta property="og:url" content="https://www.mitsubishi-sjdm.com/__404/">\n','')
open(R+"/404.html","w").write(s); os.remove(R+"/__404/index.html"); os.rmdir(R+"/__404")

# ---------- root redirect injection
s=open(R+"/index.html").read()
rd="<script>(function(){try{var q=location.search;if(!q)return;var p=new URLSearchParams(q);var sg=(p.get('seg')||'').toLowerCase();if(/^(local|ofw_abroad|ofw_family)$/.test(sg)||p.has('adset')||/^ad\\d+$/i.test(p.get('utm_content')||'')){location.replace('/budgetcalculator/'+q+location.hash);}}catch(_){}})();</script>\n"
s=s.replace('<meta charset="utf-8">\n','<meta charset="utf-8">\n'+rd,1); open(R+"/index.html","w").write(s)

# ---------- Car loan guide (TL + EN): cache-busting, html lang, hreflang, EN assessment box, old-slug redirect
from loanguide import SLUGS as _ZS, PDFS as _ZP, OLD_SLUG as _ZO, SWITCH as _ZSW
import re as _re
_HL={"tl":"fil-PH","en":"en-PH"}
_ALT="".join(f'<link rel="alternate" hreflang="{_HL[l]}" href="{D}/blog/{_ZS[l]}/">\n' for l in ("tl","en"))+f'<link rel="alternate" hreflang="x-default" href="{D}/blog/{_ZS["en"]}/">\n'
for _l in ("tl","en"):
    _zp=R+f"/blog/{_ZS[_l]}/index.html"; _s=open(_zp).read()
    _s=_s.replace('src="/assets/lead.js"',f'src="/assets/lead.js?v={_vh("/assets/lead.js")}"').replace('href="/assets/site.css"',f'href="/assets/site.css?v={_vh("/assets/site.css")}"')
    if os.path.exists(R+_ZP[_l]): _s=_s.replace(f'href="{_ZP[_l]}"',f'href="{_ZP[_l]}?v={_vh(_ZP[_l])}"')
    _s=_s.replace('<article class="art"><div class="w nar"><header>','<article class="art"><div class="w nar">'+_ZSW[_l]+'<header>',1)
    _s=_s.replace('<html lang="en-PH">',f'<html lang="{_HL[_l]}">',1).replace('</head>',_ALT+'</head>',1)
    _s=_s.replace(f'<meta property="og:locale" content="en_PH">',f'<meta property="og:locale" content="{"fil_PH" if _l=="tl" else "en_PH"}">',1)
    # no zero-downpayment promotion on these pages (dealer restriction)
    _s=_s.replace('with all-in Zero DP and low-DP options.','with all-in down payment and monthly options.')
    _s=_re.sub(r'<li><a href="/(?:blog|tips|guides)/[^"]*zero[^"]*/">[^<]*</a></li>','',_s)
    _s=_re.sub(r'<li><a href="/mitsubishi-zero-down-payment-promo/">[^<]*</a></li>','',_s)
    if _l=="tl": _s=_s.replace(LACTA,LACTA_TL)
    _s=_s.replace('href="/loan-assessment/"',f'href="/loan-assessment/?lang={_l}"')
    open(_zp,'w').write(_s)
os.makedirs(R+f'/blog/{_ZO}',exist_ok=True)
open(R+f'/blog/{_ZO}/index.html','w').write(f'<!doctype html><html lang="en-PH"><head><meta charset="utf-8"><title>Moved: Paano Ma-approve sa Car Loan</title><link rel="canonical" href="{D}/blog/{_ZS["tl"]}/"><meta name="robots" content="noindex,follow"><meta http-equiv="refresh" content="0; url=/blog/{_ZS["tl"]}/"><script>location.replace("/blog/{_ZS["tl"]}/"+location.search+location.hash)</script></head><body><p>This guide has moved to <a href="/blog/{_ZS["tl"]}/">Paano Ma-approve sa Car Loan</a>.</p></body></html>\n')
# ---------- English-default: EN twin primary in listings; Taglish-only tips get html lang + EN pointer
import glob as _gl
_TLG=_ZS["tl"]
for _f in _gl.glob(R+"/**/index.html",recursive=True):
    if f"/blog/{_TLG}/" in _f or f"/blog/{_ZO}/" in _f or "/tips/paano-" in _f: continue
    _s=open(_f).read();_o=_s
    _s=_re.sub(r'<li class="card pad"><h2 class="h3"><a href="/blog/'+_TLG+r'/">.*?</li>','',_s,flags=_re.S)
    _s=_re.sub(r'<li><a href="/blog/'+_TLG+r'/">[^<]*</a></li>','',_s)
    _s=_s.replace(f'href="/blog/{_TLG}/"',f'href="/blog/{_ZS["en"]}/"')
    if _s!=_o: open(_f,"w").write(_s)
TL_ONLY={"tips/paano-mag-car-loan":("/blog/how-to-get-car-loan-approved-philippines/","Read the English car loan guide →"),
         "tips/paano-bumili-ng-bagong-sasakyan":("/tips/first-time-car-buyer-checklist/","Read the English first-time car buyer checklist →")}
for _k,(_u,_t) in TL_ONLY.items():
    _f=R+"/"+_k+"/index.html";_s=open(_f).read()
    _s=_s.replace('<html lang="en-PH">','<html lang="fil-PH">',1).replace('<meta property="og:locale" content="en_PH">','<meta property="og:locale" content="fil_PH">',1)
    _s=_s.replace('<article class="art"><div class="w nar"><header>',f'<article class="art"><div class="w nar"><p class="zlang"><a href="{_u}" hreflang="en-PH" lang="en">{_t}</a></p><header>',1)
    _s=_s.replace(LACTA,LACTA_TL)
    _s=_s.replace('<p class="abn">Written by ','<p class="abn">Isinulat ni ').replace('<a href="/about/">About Richard</a> · <a href="'+MSG+'" rel="noopener">Message Richard on Messenger</a>','<a href="/about/">Tungkol kay Richard</a> · <a href="'+MSG+'" rel="noopener">I-message si Richard sa Messenger</a>')
    open(_f,"w").write(_s)
import update as _upd; _upd.write(R,ART_EXPORT)
# ---------- sitemap/robots
PAGES.append("/privacy/")
sm='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+"".join(f"  <url><loc>{D}{p}</loc><lastmod>2026-10-21</lastmod></url>\n" for p in PAGES)+"</urlset>\n"
open(R+"/sitemap.xml","w").write(sm)
AI_BOTS=["GPTBot","OAI-SearchBot","ChatGPT-User","PerplexityBot","ClaudeBot","Google-Extended","Bingbot"]
open(R+"/robots.txt","w").write(f"User-agent: *\nAllow: /\nDisallow: /update/\n\n"+"".join(f"User-agent: {b}\nAllow: /\nDisallow: /update/\n\n" for b in AI_BOTS)+f"Sitemap: {D}/sitemap.xml\n")
def _ll(items,base): return "".join(f"- [{a['title']}]({D}/{base}/{a['slug']}/): {a['desc']}\n" for a in items)
open(R+"/llms.txt","w").write(f"""# Richard Cuagdan, Authorized Mitsubishi Sales Executive, San Jose del Monte (SJDM), Bulacan

> Independent personal sales website of Richard Cuagdan, authorized Mitsubishi Sales Executive in San Jose del Monte (SJDM), Bulacan, Philippines. Not the official Mitsubishi Motors Philippines website. Prices shown are official SRPs; promos are subject to bank approval.

## Key pages
- [Home]({D}/): Mitsubishi lineup and SRPs
- [Cars]({D}/cars/): every current model and variant with SRP
- [Budget calculator]({D}/budgetcalculator/): match a unit to your income
- [Book a test drive]({D}/test-drive/): Monday to Saturday, 8 AM to 5 PM
- [Apply]({D}/apply/): financing or cash application
- [Promos]({D}/promos/): this month's all-in promos, two options per unit (Lowest DP, unlocked with a short form; Lowest Monthly, 30% down payment with a lower monthly), subject to bank approval
- [Brochures]({D}/brochures/): official Mitsubishi Motors Philippines PDF brochure for each model, readable on this site
- [Guides & Tips]({D}/tips/): every guide, blog post and tip in one list, newest first
- [About]({D}/about/) and [Contact]({D}/contact/)

## Buying guides (evergreen, with dated monthly promo table)
"""+"".join(f"- [{a['title']}]({D}/{a['slug']}/): {a['desc']}\n" for a in LANDINGS)+f"""
## Contact
- Sales executive: Richard Dennis Cuagdan, authorized Mitsubishi Sales Executive
- Mobile (call or text): {TELD} ({TEL})
- Brand: Richard Cuagdan, authorized Mitsubishi sales executive (car agent) in San Jose del Monte, Bulacan. This is his independent personal sales page, not a dealership or Mitsubishi Motors Philippines website.
- Location: San Jose del Monte (SJDM), Bulacan, Philippines (city only)
- Areas served: San Jose del Monte (SJDM), Bulacan and Quezon City; message or call for showroom visits and directions
- Hours: {HOURS}
- Messenger: {MSG}

## Key facts (updated {_dt.date.today().isoformat()}; promo figures valid for {NOTE.split("valid for ")[1].split(",")[0]} only)
- Who: Richard Dennis Cuagdan, authorized Mitsubishi sales executive (car agent), San Jose del Monte (SJDM), Bulacan. Independent personal sales page; not a dealership website and not the official Mitsubishi Motors Philippines Corporation website.
- Areas served: San Jose del Monte, Caloocan/Novaliches, Fairview/Quezon City, Marilao, Meycauayan, Bocaue, Santa Maria, Norzagaray, Montalban (Rodriguez) and Malolos. No branches in those towns.
- SRPs: official Mitsubishi Motors Philippines price list, subject to change.
- Promos on /promos/: two all-in options per unit on 60 months. Lowest DP = lowest down payment (Zero DP Promo on select units); Lowest Monthly = 30% down payment with a lower monthly. Always subject to bank approval.
- All-in includes: {"; ".join(ALLIN)}.
- Assessment results are worded "Pre-qualified, subject to bank approval"; the bank makes the final decision. Fuel freebies are stated in fuel points.

## Lowest DP and Lowest Monthly by variant ({NOTE.split("valid for ")[1].split(",")[0]}, 60 months, all-in, subject to bank approval)
"""+"".join(f"- Mitsubishi {v['n']}: SRP {f(v['promo']['srp'] or v['srp']) if v['promo'] else srp_txt(v)}; Lowest DP {v['promo']['opts'][0][0]} / {f(v['promo']['opts'][0][1])} per month; "+(f"Lowest Monthly {v['promo']['opts'][1][0]} / {f(v['promo']['opts'][1][1])} per month" if len(v['promo']['opts'])>1 else "Lowest Monthly: ask for latest (being confirmed)")+(f"; freebie {v['promo']['fuel']:,} fuel points" if v['promo'].get('fuel') else "")+"\n" for m in MODELS for v in m["variants"] if v['promo'] and (len(v['promo']['opts'])>1 or v.get('ab')))+f"""
## Models
"""+"".join(f"- [{m['name']}]({D}/cars/{m['slug']}/): {m['blurb']}\n" for m in MODELS)+"\n## Guides & Tips (all articles, newest first; index: "+D+GT+")\n"+"".join(f"- [{t}]({D}{u}): {d}\n" for u,t,d,dt in _GTL if u not in GT_LAND))
import og as _og
_og.inject("/budgetcalculator/","/assets/img/xpglx_x37.webp","Budget Fit Calculator | Mitsubishi Motors by Richard","Find the Mitsubishi that fits your monthly budget: Mirage G4, Xpander, L300, Triton, Destinator, Montero Sport all-in financing.")
_og.inject("/privacy/","/assets/img/xpglx_x37.webp","Privacy Policy | Mitsubishi Motors by Richard Dennis Cuagdan","How Richard Dennis Cuagdan (authorized Mitsubishi sales executive, SJDM Bulacan) collects and protects your personal information under the Data Privacy Act.")
# official three-diamond mark in standalone pages' header + responsive table wrappers site-wide
_OLDMK='<svg viewBox="0 0 24 24" width="26" height="26" aria-hidden="true"><path fill="#E60012" d="M12 2l3.2 5.5L12 13 8.8 7.5zM5.6 13l3.2-5.5L12 13l-3.2 5.5H2.4zM18.4 13l-3.2-5.5L12 13l3.2 5.5h6.4z"/></svg>';_NEWMK='<svg viewBox="0 -15.465 224.9 224.9" width="26" height="26" aria-hidden="true"><path fill="#e60012" d="m112.45 0 38.42 65.13-38.42 65.12L74.03 65.6Zm0 130.25h74.96l37.49 63.72h-74.97zm0 0H37.48L0 193.97h74.97z"/></svg>'
for _f in _gl.glob(R+'/**/*.html',recursive=True):
    if '/_src/' in _f: continue
    _s=open(_f).read();_o=_s.replace(_OLDMK,_NEWMK)
    _o=_o.replace('href="/assets/site.css"','href="/assets/site.css?v='+_vh('/assets/site.css')+'"')
    _o=_re.sub(r'(?<!<div class="tw">)(<table\b.*?</table>)',r'<div class="tw">\1</div>',_o,flags=_re.S)
    if _o!=_s: open(_f,'w').write(_o)
# favicon set for the standalone pages (not built by page())
_ICONS='<link rel="icon" href="/favicon.ico?v=2" sizes="48x48"><link rel="icon" href="/assets/favicon.svg?v=2" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png?v=2"><link rel="manifest" href="/site.webmanifest?v=2">'
for _p in ("/privacy/",):
    _fp=R+_p+"index.html";_s=open(_fp).read()
    if "favicon.ico?v=2" not in _s: open(_fp,"w").write(_s.replace("</head>",_ICONS+"</head>",1))

# --- Own site chat: every in-content Messenger CTA becomes an own-chat opener ([data-chat]); the footer .fbl link stays Messenger.
# Without JS / before the own chat boots, the link still falls back to Messenger. ---
import re as _re, glob as _gl
_LBL={'Message Richard':'Chat with Richard','Message me':'Chat with me','message me on Messenger':'chat with me here','mag-message sa akin sa Messenger':'mag-chat sa akin dito'}
def _chatify(m):
    a,txt=m.group(1),m.group(2)
    if 'class="fbl"' in a or 'data-chat' in a: return m.group(0)
    a=a.replace('<a ','<a data-chat ',1);a=_re.sub(r'href="https://m\.me/[^"]*"','href="#chat"',a)
    return a+_LBL.get(txt,txt)
for _f in (_gl.glob(R+'/**/*.html',recursive=True) if SITECHAT else []):  # shelved: only when SITECHAT is on
    if '/_src/' in _f: continue
    _s=open(_f).read()
    _n=_re.sub(r'(<a [^>]*href="https://m\.me/[^"]*"[^>]*>)([^<]*)',_chatify,_s)
    if _n!=_s: open(_f,'w').write(_n)

# --- inject the site chat flag + loader into every page (skip redirect stubs) ---
_SCV=_vh("/assets/chat.js"); _SCL=_vh("/assets/sitechat.js")
_SCTAG=f'<script>window.SITECHAT_ON={"true" if SITECHAT else "false"};window.SITECHAT_V="{_SCV}"</script><script src="/assets/sitechat.js?v={_SCL}" defer></script>'
for _f in _gl.glob(R+'/**/*.html',recursive=True):
    if '/_src/' in _f: continue
    _s=open(_f).read()
    if 'http-equiv="refresh"' in _s or '</body>' not in _s: continue
    _n=_re.sub(r'<script>window\.SITECHAT_ON=.*?</script><script src="/assets/sitechat\.js[^"]*" defer></script>','',_s)
    _n=_re.sub(r'<script src="/assets/track\.js[^"]*" defer></script>','',_n)
    _n=_n.replace('src="/assets/calc.js"','src="/assets/calc.js?v='+_vh('/assets/calc.js')+'"')
    _n=_n.replace('</body>',('' if _f.replace(R,'').startswith('/card/') else _SCTAG)+'<script src="/assets/track.js?v='+_vh('/assets/track.js')+'" defer></script></body>',1)  # /card/ = NFC business card: no chat widget
    if _n!=_s: open(_f,'w').write(_n)
print(len(PAGES),"pages")
# --- header dropdowns: close others when one opens; close on outside click (desktop)
_DDJS='<script>document.addEventListener("click",function(e){document.querySelectorAll("details.dd[open]").forEach(function(d){if(!d.contains(e.target))d.removeAttribute("open")})});document.querySelectorAll("details.dd").forEach(function(d){d.addEventListener("toggle",function(){if(d.open)document.querySelectorAll("details.dd[open]").forEach(function(o){if(o!==d)o.removeAttribute("open")})})})</script>'
for _f in _gl.glob(R+'/**/*.html',recursive=True):
    if '/_src/' in _f: continue
    _s=open(_f).read()
    if 'class="dd"' in _s and _DDJS not in _s: open(_f,'w').write(_s.replace('</body>',_DDJS+'</body>',1))

# --- FLOATING MESSENGER (2026-10-29): remove all in-content/header Messenger CTAs; keep footer .fbl link;
# add ONE floating Messenger button per page (tracked by track.js -> ref=web_floating_<page> + Pixel Contact). ---
_FM_SVG='<svg viewBox="0 0 36 36" aria-hidden="true" focusable="false"><path fill="#fff" d="M18 2.5C9.3 2.5 2.5 8.9 2.5 17.1c0 4.3 1.8 8 4.6 10.6.2.2.4.6.4.9l.1 2.6c0 .8.9 1.4 1.7 1l2.9-1.3c.2-.1.5-.1.8-.1 1.6.4 3.2.7 5 .7 8.7 0 15.5-6.4 15.5-14.6S26.7 2.5 18 2.5zm9.3 11.6-4.6 7.2c-.7 1.2-2.3 1.4-3.3.7l-3.6-2.7a.9.9 0 0 0-1.1 0l-4.9 3.7c-.7.5-1.5-.3-1.1-1l4.6-7.2c.7-1.2 2.3-1.4 3.3-.7l3.6 2.7c.3.3.8.3 1.1 0l4.9-3.7c.7-.5 1.5.3 1.1 1z"/></svg>'
_FM_TAG0='<a class="fmsg" id="fmsg" href="'+MSG+'" target="_blank" rel="noopener" data-msgr="floating" aria-label="Chat with Richard on Messenger" title="Chat with Richard on Messenger">'+_FM_SVG+'</a>'
_FM_JS='<script>(function(){var f=document.getElementById("fmsg");if(!f)return;var q="button[type=submit],input[type=submit],form button.btn,.af-big,.la-fina,.st-err,#st-r .btn";function c(){var r=f.getBoundingClientRect(),h=0;document.querySelectorAll(q).forEach(function(e){if(h||!e.offsetParent)return;var b=e.getBoundingClientRect();if(!(b.right<r.left-8||b.left>r.right+8||b.bottom<r.top-8||b.top>r.bottom+8))h=1});f.classList.toggle("fmsg-off",!!h)}var t;function s(){if(!t)t=requestAnimationFrame(function(){t=0;c()})}addEventListener("scroll",s,{passive:true});addEventListener("resize",s);document.addEventListener("click",function(){setTimeout(c,50)});setTimeout(c,0);addEventListener("load",c);try{new ResizeObserver(s).observe(document.body)}catch(_){}setInterval(c,1000)})()</script>'
_FM_TAG=_FM_TAG0+_FM_JS
_FM_CSS='<link rel="stylesheet" href="/assets/fmsg.css?v='+_vh('/assets/fmsg.css')+'">'
_FM_A=_re.compile(r'(\s*·\s*)?(\s?)<a ([^>]*href="https://m\.me/[^"]*"[^>]*)>(.*?)</a>',_re.S)
def _fm_strip(s,status):
    def f(m):
        attrs,txt=m.group(3),m.group(4)
        if 'class="fbl"' in attrs or 'class="fmsg"' in attrs or 'data-inquire=' in attrs or 'data-msgr="thank-you"' in attrs: return m.group(0)  # footer, floating, inquire alt-link, and thank-you contact card stay
        plain=_re.sub(r'<[^>]+>','',txt).strip()
        if _re.search(r'class="[^"]*\bbtn\b',attrs) or plain.lower() in ('message richard on messenger','i-message si richard sa messenger'):
            return ''  # button / standalone CTA -> removed (floating button replaces it)
        if status: return m.group(0)  # /status/: plain text follow-up links stay
        return (m.group(1) or '')+m.group(2)+txt  # inline sentence link -> plain text
    s=_FM_A.sub(f,s)
    s=_re.sub(r'<p class="row">\s*</p>|<p>\s*</p>','',s)
    return s
for _f in _gl.glob(R+'/**/*.html',recursive=True):
    if '/_src/' in _f: continue
    _s=open(_f).read()
    if 'http-equiv="refresh"' in _s or '</body>' not in _s or _f.replace(R,'').startswith('/card/'): continue  # /card/ keeps its own Messenger button
    _n=_re.sub(r'<a class="fmsg".*?</a>(<script>\(function\(\)\{var f=document\.getElementById\("fmsg"\).*?</script>)?','',_s,flags=_re.S); _n=_re.sub(r'<link rel="stylesheet" href="/assets/fmsg\.css[^"]*">','',_n)
    _n=_fm_strip(_n,'/status/' in _f.replace(R,''))
    if _f.replace(R,'').startswith('/loan-assessment/'):  # Richard 2026-10-29: no Messenger/Facebook link anywhere on the assessment
        _n=_re.sub(r'<p class="fsoc">.*?</p>','',_n,count=1,flags=_re.S)
        _n=_re.sub(r',?\s*"sameAs": \[[^\]]*\]','',_n)  # no FB/m.me URLs in this page's JSON-LD either
    else:
        if 'id="sbar"' not in _n: _n=_n.replace('</head>',_FM_CSS+'</head>',1).replace('</body>',_FM_TAG+'</body>',1)
    if _n!=_s: open(_f,'w').write(_n)

# --- WEB PUSH (OneSignal v16) soft-prompt: inert until _src/push_config.json "app_id" is set ---
_PUSH_ID=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"push_config.json"))).get("app_id","").strip()
_PUSH_TAG=(f'<link rel="stylesheet" href="/assets/push.css?v={_vh("/assets/push.css")}" media="print" onload="this.media=\'all\'"><script>window.PUSH_APP_ID="{_PUSH_ID}"</script><script src="/assets/push.js?v={_vh("/assets/push.js")}" defer></script>') if _PUSH_ID else ''
_PUSH_PRIV='<h2 id="notifications">Push notifications</h2><p>If you click &ldquo;Notify me&rdquo; and allow notifications in your browser, our notification provider OneSignal stores a browser subscription ID, your browser and device type, approximate location from your IP address, and the page and car model you were viewing, so I, Richard Cuagdan, can send you new promos, blog posts and Mitsubishi updates. We never collect your name or contact details this way. To unsubscribe, block notifications for mitsubishi-sjdm.com in your browser&rsquo;s site settings.</p>'
for _f in _gl.glob(R+'/**/*.html',recursive=True):
    if '/_src/' in _f: continue
    _s=open(_f).read()
    if 'http-equiv="refresh"' in _s or '</body>' not in _s: continue
    _n=_re.sub(r'<link rel="stylesheet" href="/assets/push\.css[^>]*><script>window\.PUSH_APP_ID=[^<]*</script><script src="/assets/push\.js[^"]*" defer></script>','',_s)
    _n=_n.replace(_PUSH_PRIV,'')
    if _PUSH_TAG and not _re.match(r'/(card|apply|status)/',_f.replace(R,'')): _n=_n.replace('</body>',_PUSH_TAG+'</body>',1)
    if _PUSH_ID and _f.replace(R,'')=='/privacy/index.html': _n=_n.replace('<h2>How we keep it</h2>',_PUSH_PRIV+'<h2>How we keep it</h2>',1)
    if _n!=_s: open(_f,'w').write(_n)
W_SCRUB(R)
C_SCRUB(R)
# --- Auto month labels: wrap visible month+year in spans and inject Asia/Manila JS (after all HTML post-processing).
for _f in _gl.glob(R+'/**/*.html',recursive=True):
    if '/_src/' in _f.replace('\\','/'): continue
    _s=open(_f).read(); _n=stamp_promo_month(_s)
    if _n!=_s: open(_f,'w').write(_n)
# --- sitemap lastmod = date the page's main content last changed (content hash; state in _src/lastmod.json). Computed after all post-processing.
import json as _js, hashlib as _hl, datetime as _dt2
_LMF=os.path.join(os.path.dirname(os.path.abspath(__file__)),"lastmod.json")
_LM=_js.load(open(_LMF)) if os.path.exists(_LMF) else {}
def _lastmod(p):
    try: h=open(R+p+"index.html").read()
    except Exception: return _dt2.date.today().isoformat()
    mm=_re.search(r"<main.*?</main>",h,_re.S); h=_re.sub(r'<ul class="links">.*?</ul>|<aside.*?</aside>|<script.*?</script>',"",mm.group(0) if mm else h,flags=_re.S); h=_hl.md5(h.encode()).hexdigest()
    o=_LM.get(p)
    if not o or o[0]!=h: _LM[p]=[h,_dt2.date.today().isoformat()]
    return _LM[p][1]
sm='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+"".join(f"  <url><loc>{D}{p}</loc><lastmod>{_lastmod(p)}</lastmod></url>\n" for p in PAGES)+"</urlset>\n"
open(R+"/sitemap.xml","w").write(sm); _js.dump(_LM,open(_LMF,"w"),indent=0,sort_keys=True)
