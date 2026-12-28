#!/usr/bin/env python3
"""JunLin｜AI 個人網站產生器
用法：python3 build.py
讀取 content/pages、content/posts 的 .md，輸出完整靜態網站到 docs/（GitHub Pages 發佈這個資料夾）。
新增文章：在 content/posts 放一個 .md（照現有檔案的開頭格式），重新執行 build.py。
"""
import html, json, os, re, shutil, urllib.parse
from pathlib import Path
import markdown
from markdown.extensions.toc import TocExtension, slugify_unicode

ROOT = Path(__file__).parent
SRC = ROOT / "content"
OUT = ROOT / "docs"
SITE = "https://1123junlin.com"
NAME = "JunLin｜AI"
PERSON = "賴俊燐"
EMAIL = "oth.1123junlin@gmail.com"
DESC = "AI 應用師賴俊燐（JunLin），協助個人與企業把 AI 用進每天的工作：AI 教育訓練與企業內訓、客製 AI 工具與自動化流程、網站 SEO／AIEO 優化、企業 AI 導入，以及 1 對 1 AI 工具諮詢"
# 首頁在搜尋結果顯示的標題與描述（社群分享仍用 NAME 與 DESC）
HOME_SEO_TITLE = "JunLin 賴俊燐｜AI 應用師：AI 工具諮詢、企業內訓與自動化"
HOME_SEO_DESC = "想用 AI，卻不知道從哪裡開始？AI 應用師賴俊燐（JunLin）從你的工作流程出發，提供 1 對 1 AI 工具諮詢（60 分鐘 NT$500）、企業內訓、客製自動化與網站 SEO／AIEO 優化。"
SOCIAL = [
    ("Instagram", "https://www.instagram.com/lailai.rex/"),
    ("Facebook", "https://www.facebook.com/lai.ting.hao.857999/"),
    ("LinkedIn", "https://www.linkedin.com/in/jun-lin-lai-8775a9169/"),
    ("Threads", "https://www.threads.com/@lailai.rex"),
    ("X", "https://x.com/rexlai1123"),
    ("ORCID", "https://orcid.org/0009-0005-0464-6276"),
]
NAV = [("關於我", "/about/"), ("服務", "/services/"), ("作品", "/portfolio/"),
       ("訪談", "/interview/"), ("文章", "/blog/"),
       ("常見問題", "/faq/")]
PAGE_ORDER = ["about", "services", "portfolio", "interview", "faq"]
PORTRAIT = "/images/2026/07/20260711-ljl.png"
# 文章改網址時，舊網址自動轉到新網址

BRAND_LINKS = {"SENZFOR 企業成長平台": "https://senzfor.com/", "Doreen": "https://www.instagram.com/joning0924/"}
def brand_link(t):
    for k, u in BRAND_LINKS.items():
        t = t.replace(k, f'<a href="{u}" target="_blank" rel="noopener">{k}</a>')
    return t

REDIRECTS = {
    "/2026/12/17/everyone-busy-no-one-sees-the-whole-picture/": "/2026/12/16/everyone-busy-no-one-sees-the-whole-picture/",
    "/2026/11/19/ai-daily-operations-dr-hao-november-2026/": "/2026/11/18/ai-daily-operations-dr-hao-november-2026/",
    "/activities/": "/",
    "/2026/12/06/christmas-floral-handmade-no-right-or-wrong/": "/2026/12/05/christmas-floral-handmade-no-right-or-wrong/",
    "/2026/07/25/ent33/": "/2026/07/25/google-business-profile-course-review/",
    "/2026/08/30/ent33-3/": "/2026/08/30/ai-digital-moat-workshop/",
    "/2026/09/02/從科技業看-dyson-camerajet：當-ai-從提醒走向執行，智慧牙刷正/": "/2026/09/02/dyson-camerajet-ai-toothbrush/",
    "/2026/10/16/short-video-ip-strategy-course-notes/": "/2026/10/15/short-video-ip-strategy-course-notes/",
    "/2026/07/25/google-business-profile-course-review/comment-page-1/": "/2026/07/25/google-business-profile-course-review/",
    "/2026/08/30/ai-digital-moat-workshop/comment-page-1/": "/2026/08/30/ai-digital-moat-workshop/",
    "/category/知識觀點/": "/blog/",
    "/contact/": "/#contact",
}
GA_TAG = """<script async src="https://www.googletagmanager.com/gtag/js?id=G-S07YZ40RES"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}var me='';try{var q=new URLSearchParams(location.search).get('me');if(q==='1')localStorage.setItem('ga_me','1');if(q==='0')localStorage.removeItem('ga_me');me=localStorage.getItem('ga_me')||''}catch(e){}
gtag('js',new Date());gtag('config','G-S07YZ40RES',me?{traffic_type:'internal'}:{});</script>
<script>(function(){function ev(n,p){gtag('event',n,p||{})}
document.addEventListener('click',function(e){var t=e.target;if(!t.closest)return;var s=t.closest('summary');
if(s){var d=s.parentNode;if(d.open)return;if(s.classList.contains('nav-toggle'))ev('menu_open');else if(!s.closest('.toc'))ev('faq_click',{faq_question:s.innerText.trim().slice(0,100)});return}
var a=t.closest('a[href]');if(!a)return;var p={link_text:(a.innerText||a.getAttribute('aria-label')||'').trim().replace(/\\s+/g,' ').slice(0,100),link_url:a.href};
ev('link_click',p);if(/^mailto:/.test(a.href)&&a.closest('#ai-tool-consult'))ev('consult_booking',p);else if(/#ai-tool-consult$/.test(a.href))ev('consult_entry',p);if(/instagram\\.com/.test(a.href))ev('ig_click',p)},true);
[30,60,180].forEach(function(s){setTimeout(function(){ev('time_on_page',{seconds:s})},s*1000)});
var done={};window.addEventListener('scroll',function(){var m=document.documentElement.scrollHeight-innerHeight,pc=m<=0?100:scrollY/m*100;
[25,50,75,100].forEach(function(x){if(!done[x]&&pc>=x-0.5){done[x]=1;ev('scroll_depth',{percent:x})}})},{passive:true})})();</script>"""
FONTS = "https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;700&family=Noto+Serif+TC:wght@500;700&display=swap"
CSS = re.sub(r"/\*.*?\*/|\s*\n\s*", "", (ROOT / "assets" / "style.css").read_text(encoding="utf-8"), flags=re.S)

# ---------- 讀取 ----------
def parse(path):
    raw = path.read_text(encoding="utf-8")
    meta, body = {}, raw
    if raw.startswith("---"):
        _, fm, body = raw.split("---", 2)
        for line in fm.strip().splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
    return meta, body.strip()

posts = []
for p in sorted((SRC / "posts").glob("*.md")):
    m, b = parse(p)
    d = m["date"][:10]
    y, mo, da = d.split("-")
    m["path"] = f"/{y}/{mo}/{da}/{m['slug']}/"
    m["d"] = d
    m["file"] = p.name
    m["body"] = b
    posts.append(m)
posts.sort(key=lambda x: x["date"], reverse=True)

pages = {}
for p in (SRC / "pages").glob("*.md"):
    m, b = parse(p)
    m["file"] = p.name
    m["body"] = b
    m["path"] = "/" if p.stem == "index" else f"/{p.stem}/"
    pages[p.stem] = m

LINKMAP = {x["file"]: x["path"] for x in posts}
LINKMAP.update({x["file"]: x["path"] for x in pages.values()})

# ---------- Markdown → HTML ----------
YT = re.compile(r'<p><a href="https://www\.youtube\.com/(watch\?v=|shorts/)([\w-]+)">([^<]*)</a></p>')

def yt_embed(m):
    short = m.group(1) == "shorts/"
    vid, title = m.group(2), html.escape(html.unescape(m.group(3)), quote=True)
    cls = "video short" if short else "video"
    return (f'<div class="{cls}"><iframe src="https://www.youtube-nocookie.com/embed/{vid}" '
            f'title="{title}" loading="lazy" allow="accelerometer; encrypted-media; gyroscope; picture-in-picture; web-share" '
            f'allowfullscreen></iframe></div>')

YT_ITEM = re.compile(r'<li><a href="https://www\.youtube\.com/(watch\?v=|shorts/)([\w-]+)">([^<]*)</a></li>')
YT_LIST = re.compile(r'<ul>\s*(?:<li><a href="https://www\.youtube\.com/(?:watch\?v=|shorts/)[\w-]+">[^<]*</a></li>\s*)+</ul>')

def yt_grid(m):
    items = []
    for it in YT_ITEM.finditer(m.group(0)):
        frame = yt_embed(it).replace('<div class="video short">', '<div class="video short">', 1)
        items.append(f'<figure>{frame}<figcaption>{it.group(3)}</figcaption></figure>')
    return f'<div class="video-grid">{"".join(items)}</div>'

def md(text):
    h = markdown.markdown(text, extensions=["tables", "sane_lists", TocExtension(slugify=slugify_unicode, toc_depth="2-3")])
    h = re.sub(r'<!--.*?-->', '', h, flags=re.S)
    h = h.replace('<table>', '<div class="table-wrap"><table>').replace('</table>', '</table></div>')
    def fix(m):
        href = m.group(1)
        if href.endswith(".md"):
            return f'href="{LINKMAP.get(os.path.basename(href), href)}"'
        return m.group(0)
    h = re.sub(r'href="([^"]+)"', fix, h)
    h = YT_LIST.sub(yt_grid, h)
    h = YT.sub(yt_embed, h)
    h = re.sub(r'href="(https?://(?!1123junlin\.com)[^"]+)"', r'href="\1" target="_blank" rel="noopener"', h)
    h = re.sub(r'<p>(<img [^>]*?title="([^"]+)"[^>]*>)</p>', lambda m: f'<figure class="cap">{re.sub(r' title="[^"]*"', '', m.group(1))}<figcaption>{brand_link(m.group(2))}</figcaption></figure>', h)
    h = h.replace("<img ", '<img loading="lazy" decoding="async" ')
    return h

def first_img(text):
    m = re.search(r'!\[[^\]]*\]\((/images/[^)\s]+)\)', text)
    return m.group(1) if m else None

def esc(s):
    return html.escape(s, quote=True)

def zh_date(d):
    y, m, dd = d.split("-")
    return f"{y}年{int(m)}月{int(dd)}日"

# ---------- 版型 ----------
def layout(title, desc, body, path, ld=None, image=None, og_type="website", after_cta="", seo_title=None, seo_desc=None):
    full = f"{title}｜{NAME}" if title != NAME else NAME
    img = SITE + (image or PORTRAIT)
    nav = "".join(
        f'<li><a href="{u}"{" aria-current=page" if u != "/#contact" and (path == u or (u == "/blog/" and re.match(r"^/\d{4}/", path))) else ""}>{n}</a></li>'
        for n, u in NAV)
    if path not in ("/", "/404.html"):
        crumbs = [("首頁", "/")]
        if re.match(r"^/\d{4}/", path):
            crumbs.append(("文章", "/blog/"))
        crumbs.append((title, path))
        ld = list(ld or []) + [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(crumbs)]}]
    lds = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    year = posts[0]["d"][:4] if posts else "2026"
    social = "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{n}</a></li>' for n, u in SOCIAL)
    navlinks = "".join(f'<li><a href="{u}">{n}</a></li>' for n, u in NAV if u != "/#contact")
    foot = (f'<footer class="site-foot2" id="contact">'
            f'<section class="foot-cta"><div class="wrap"><p class="eb center"><i></i>Contact</p>'
            f'<h2>想合作、邀請演講，或聊聊 AI 應用？</h2>'
            f'<p>如果您想上節目接受訪談、討論 AI 應用開發、邀約講座課程，歡迎來信。</p>'
            f'<div class="btns center"><a class="btn btn-main" href="mailto:{EMAIL}">寄信聯絡</a><a class="btn btn-ghost" href="/services/">看服務項目</a></div>'
            f'</div></section>{after_cta}'
            f'<div class="foot-main"><div class="wrap foot-grid">'
            f'<div><a class="brand" href="/">JunLin<span>｜AI</span></a><p>白袍人生學院特助兼 AI 應用師。<br>把 AI 落地，變成真正能用的工具。</p></div>'
            f'<div><h3>網站導覽</h3><ul>{navlinks}</ul></div>'
            f'<div><h3>聯絡與社群</h3><ul><li><a href="mailto:{EMAIL}">{EMAIL}</a></li>{social}</ul></div>'
            f'</div><div class="wrap foot-bottom">© {year} {PERSON}（JunLin）</div></div></footer>'
            f'<a class="totop" href="#main" aria-label="回到頁首">↑</a>')
    EN = {"/about/": "About", "/services/": "Services", "/portfolio/": "Works", "/interview/": "Interview",
          "/blog/": "Journal", "/faq/": "FAQ"}
    eb = EN.get(path) or ("Journal" if re.match(r"^/\d{4}/", path) else "")
    if eb:
        body = body.replace('<header class="page-head">', f'<header class="page-head"><p class="eb"><i></i>{eb}</p>', 1)
    return f"""<!doctype html>
<html lang="zh-Hant-TW">
<head>
<meta charset="utf-8">
{GA_TAG}
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(seo_title or full)}</title>
<meta name="description" content="{esc(seo_desc or desc)}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{esc(full)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{img}">
<meta property="og:locale" content="zh_TW">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preload" as="style" href="{FONTS}" onload="this.onload=null;this.rel='stylesheet'">
<noscript><link rel="stylesheet" href="{FONTS}"></noscript>
{'<link rel="preload" as="image" href="'+PORTRAIT+'" fetchpriority="high">' if path == "/" else ''}
<style>{CSS}</style>
{lds}
</head>
<body>
<a class="skip" href="#main">跳到主要內容</a>
<header class="site-head"><div class="wrap">
<a class="brand has-logo" href="/"><img src="/assets/logo.png" alt="" width="38" height="38">JunLin<span>｜AI</span></a>
<nav class="nav-desk" aria-label="主選單"><ul>{nav}</ul></nav>
<a class="head-cta" href="#contact">聯絡合作</a>
<details class="nav"><summary class="nav-toggle">選單</summary><ul>{nav}</ul></details>
</div></header>
<main id="main">
{body}
</main>
{foot}
<script>(function(){{var rm=window.matchMedia&&matchMedia("(prefers-reduced-motion: reduce)").matches;if(rm||!("IntersectionObserver"in window))return;
var sel=".sec-head,.pillar,.card,.ab-grid>*,.band-grid>*,.stats,.route,.timeline li,.foot-cta .wrap,.hero .wrap>*,.evt-card,.svc,.svc2,.svc-jump,.ep,.prose>figure,.post-hero";
var els=document.querySelectorAll(sel);els.forEach(function(e,i){{e.classList.add("rv");e.style.transitionDelay=(i%3)*80+"ms"}});
var io=new IntersectionObserver(function(es){{es.forEach(function(en){{if(!en.isIntersecting)return;var e=en.target;e.classList.add("in");io.unobserve(e);
e.querySelectorAll&&e.querySelectorAll("[data-n]").forEach(function(b){{var n=+b.dataset.n,t0=null;function step(ts){{t0=t0||ts;var k=Math.min((ts-t0)/1200,1);b.textContent=Math.round(n*(1-Math.pow(1-k,3)));if(k<1)requestAnimationFrame(step)}}requestAnimationFrame(step)}})}})}},{{rootMargin:"0px 0px -8% 0px"}});
els.forEach(function(e){{io.observe(e)}});}})();</script>
</body>
</html>
"""

PERSON_LD = {
    "@context": "https://schema.org", "@type": "Person", "@id": SITE + "/#person",
    "name": PERSON, "alternateName": ["JunLin", "Jun-Lin Lai"], "url": SITE + "/about/",
    "image": SITE + PORTRAIT, "email": "mailto:" + EMAIL, "jobTitle": "特助兼AI應用師",
    "worksFor": {"@type": "Organization", "name": "白袍人生學院", "url": "https://course.ent33ent.com/"},
    "knowsAbout": ["AI應用規劃", "生成式AI", "工作流程自動化", "課程規劃與執行", "網站維護", "SEO", "AIEO", "數位轉型"],
    "knowsLanguage": "zh-TW", "sameAs": [u for _, u in SOCIAL],
}

VARIANTS = (480, 960)
_dims = {}

def img_attrs(m):
    tag = m.group(0)
    src = re.search(r'src="(/images/[^"]+)"', tag)
    if not src or "srcset=" in tag:
        return tag
    url = src.group(1)
    f = OUT / urllib.parse.unquote(url).lstrip("/")
    if not f.exists():
        return tag
    if f not in _dims:
        from PIL import Image
        try:
            _dims[f] = Image.open(f).size
        except Exception:
            _dims[f] = None
    if not _dims[f]:
        return tag
    w, h = _dims[f]
    base, ext = url.rsplit(".", 1)
    srcs = [f"{base}-{v}w.{ext} {v}w" for v in VARIANTS if (f.with_name(f"{f.stem}-{v}w{f.suffix}")).exists()]
    extra = ""
    if "width=" not in tag:
        extra += f' width="{w}" height="{h}"'
    if srcs:
        extra += f' srcset="{", ".join(srcs + [f"{url} {w}w"])}" sizes="(max-width: 720px) 100vw, 720px"'
    return tag[:-1].rstrip("/").rstrip() + extra + ">"

def write(path, content):
    content = re.sub(r'<img [^>]*>', img_attrs, content)
    f = OUT / path.strip("/") / "index.html" if not path.endswith(".html") else OUT / path.strip("/")
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(content, encoding="utf-8")


# 服務圖示：細線條 SVG，顏色跟著主色
_S = 'viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"'
ICONS = {
    # 分享：兩個對話框
    "/images/2026/07/service-01.png": f'<svg {_S}><path d="M8 11h20a3 3 0 0 1 3 3v9a3 3 0 0 1-3 3H17l-6 5v-5H8a3 3 0 0 1-3-3v-9a3 3 0 0 1 3-3z"/><path d="M31 18h9a3 3 0 0 1 3 3v9a3 3 0 0 1-3 3h-3v5l-6-5h-7a3 3 0 0 1-3-3v-1"/><path d="M11 17.5h14M11 21h9"/></svg>',
    # 建構：疊起來的積木加程式括號
    "/images/2026/07/service-02-3.png": f'<svg {_S}><rect x="6" y="26" width="16" height="14" rx="2"/><rect x="26" y="26" width="16" height="14" rx="2"/><rect x="16" y="8" width="16" height="14" rx="2"/><path d="M21.5 12.5 19 15l2.5 2.5M26.5 12.5 29 15l-2.5 2.5"/></svg>',
    # 優化：上升折線加放大鏡
    "/images/2026/07/service-03.png": f'<svg {_S}><path d="M6 40h36"/><path d="M8 32l8-8 6 5 10-12"/><path d="M27 17h5v5"/><circle cx="35" cy="31" r="5"/><path d="m38.5 34.5 4 4"/></svg>',
    # 轉型：循環箭頭圍著方塊
    "/images/2026/07/service-04-1-1.png": f'<svg {_S}><path d="M38 20a15 15 0 0 0-26.5-5"/><path d="M11 8v7h7"/><path d="M10 28a15 15 0 0 0 26.5 5"/><path d="M37 40v-7h-7"/><rect x="18" y="18" width="12" height="12" rx="2"/></svg>',
}

# ---------- 首頁 ----------
def post_card(p):
    img = p.get("featured_image", "").replace("https://1123junlin.com/wp-content/uploads/", "/images/") or first_img(p["body"])
    fit = ' style="object-fit:contain"' if p.get("cover_fit") == "contain" else ""
    ph = (f'<div class="ph"><img src="{img}" alt=""{fit} loading="lazy" decoding="async"></div>' if img
          else f'<div class="ph noimg">{esc(p.get("category",""))}</div>')
    tag = f'<span class="tag">{esc(p.get("category",""))}</span>' if p.get("category") else ""
    return f'<a class="card" href="{p["path"]}">{ph}<div class="card-b">{tag}<span class="d">{zh_date(p["d"])}</span><h3>{esc(p["title"])}</h3><span class="go">閱讀文章</span></div></a>'

# ---------- 近期講座（首頁） ----------
EVENT = {
    "name": "AI 工具這麼多，我該從哪個開始？從零入門到個人化 AI 助手",
    "url": "https://hypelink.app/@xlittleprince/events/reading-star-ai-rex-20261126",
    "image": "https://static.accupass.com/eventbanner/2610270616391181758718.jpg",
    "start": "2026-11-26T21:00:00+08:00", "end": "2026-11-26T22:00:00+08:00", "hide_after": "2026-12-03T23:59:00+08:00",
    "when": "2026／11／26（四）21:00–22:00",
    "org": "閱讀星世界",
}

import datetime as _dt
EVENT_LIVE = _dt.datetime.now(_dt.timezone(_dt.timedelta(hours=8))) <= _dt.datetime.fromisoformat(EVENT["hide_after"])

def event_section():
    e = EVENT
    return f"""<section class="evt" id="event" data-end="{e['hide_after']}" aria-label="近期講座"><div class="wrap">
  <p class="eb"><i></i>近期講座</p>
  <p class="evt-note">課程日期異動到12/3(四) ，將贈送價值NT$3,000 AI 製作短影音的skill，報名請洽<a href="mailto:oth.1123junlin@gmail.com">信箱</a>。</p>
  <a class="evt-card" href="{e['url']}" target="_blank" rel="noopener">
    <span class="evt-img"><img src="{e['image']}" alt="Rex（賴俊燐）主講〈{esc(e['name'])}〉線上直播講座主視覺" width="1080" height="540" decoding="async"></span>
    <span class="evt-body">
      <span class="evt-badge">YouTube 線上直播</span>
      <span class="evt-t">{esc(e['name'])}</span>
      <span class="evt-meta">{e['when']}｜主辦：{e['org']}</span>
      <span class="evt-list"><span>新手先從哪個 AI 工具開始</span><span>AI 除了聊天還能做什麼</span><span>現場示範打造個人化 AI 助手</span></span>
      <span class="btn btn-main evt-btn">立即報名</span>
    </span>
  </a>
</div></section>
<script>(function(){{var s=document.getElementById('event');if(s&&Date.now()>Date.parse(s.dataset.end))s.remove();}})();</script>
"""

def home():
    pillars = [
        ("分享", "Share", "透過演講、授課、訪談，分享創業觀點與 AI 應用。", "/images/2026/07/service-01.png"),
        ("建構", "Build", "依需求開發 AI 與自動化流程，提升團隊效率。", "/images/2026/07/service-02-3.png"),
        ("優化", "Optimize", "從網站架構、內容規劃，優化搜尋能見度與使用者體驗。", "/images/2026/07/service-03.png"),
        ("轉型", "Transform", "協助企業導入 AI，建立數位工作模式。", "/images/2026/07/service-04-1-1.png"),
    ]
    timeline = [
        ("2026.10.18", "台灣醫用雷射光電學會秋季年會", "以非醫師身分參與，記錄 AI 時代的數位護城河", "/2026/10/21/taiwan-medical-laser-photonics-society-2026/"),
        ("2026.09.12", "TEDxRenaiRoad 2026", "以工作人員身分參與第三屆大會", "/2026/09/12/tedx-renairoad-2026-volunteer-reflection/"),
        ("2026.09.05", "來日方腸醫學研討會", "從篝火計畫 09 聚走到台南的跨界學習", "/2026/09/06/campfire-09-colorectal-health-2026/"),
        ("2026.07.03", "AllPlayer Studio", "訪談華書基金會執行長", "/interview/"),
        ("2026.06.27", "白袍人生學院 2026 高峰年會", "共學共好的醫師社群年會", "/2026/06/27/dr-hao-summit-2026/"),
        ("2026.06.26", "AI 課程教學", "強化服務業人才韌性計畫：AI 新品需求預測與上市策略", None),
        ("2026.05.09", "大專生涯發展協會", "2026 志工大會", None),
    ]
    interviews = [(e[0], e[1], e[2]) for e in EPISODES[:3]]  # 跟訪談分頁同一份資料，自動取最新 3 集
    routes = [
        ("想邀請演講、課程或訪談", "AI 應用講座、課程規劃與節目訪談，來信附上主題、對象、時間與形式。", "看服務項目", "/services/"),
        ("想把 AI 導入工作流程", "從日常行政到團隊流程，找出能交給 AI 與自動化的環節。", "看作品", "/portfolio/"),
        ("想讓網站被搜尋與 AI 讀懂", "網站架構、內容規劃與結構化資料，提升 SEO 與 AIEO。", "看常見問題", "/faq/"),
    ]
    body = f"""
<section class="kv2" aria-label="JunLin｜AI 主視覺">
<div class="kv2-art">
  <div class="kv2-sun" aria-hidden="true"></div>
  <svg class="kv2-line" viewBox="0 0 1920 520" preserveAspectRatio="none" aria-hidden="true"><path d="M1290 150 C 1420 80, 1560 70, 1660 120 S 1560 260, 1400 330 S 1560 450, 1720 380"/></svg>
  <div class="kv2-text">
    <p class="kv2-kicker">幕後的 AI 應用師</p>
    <p class="kv2-mark">JunLin<span class="kv2-bar">｜</span><span class="kv2-ai">AI</span></p>
    <p class="kv2-line1">把 AI 落地，變成真正能用的工具</p>
  </div>
  <ul class="kv2-cards"><li class="kc kc1"><span class="kc-ico"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="6" y="9" width="36" height="24" rx="2"/><path d="M24 33v6M17 39h14"/><path d="M13 17h14M13 22h20M13 27h9"/></svg></span><span class="kc-t">課程規劃</span><span class="kc-s">教案與講座</span></li><li class="kc kc2"><span class="kc-ico"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="8" width="13" height="10" rx="5"/><rect x="30" y="8" width="13" height="10" rx="1.5"/><path d="M24 26 31 33 24 40 17 33z"/><path d="M18 13h12M36.5 18v6l-6 5M11.5 18v6l6 5"/></svg></span><span class="kc-t">AI 工作流</span><span class="kc-s">把流程交給 AI</span></li><li class="kc kc3"><span class="kc-ico"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="8" width="38" height="30" rx="3"/><path d="M5 15h38"/><circle cx="10" cy="11.5" r=".8"/><circle cx="14" cy="11.5" r=".8"/><path d="M12 23h14M12 28h20M12 33h10"/></svg></span><span class="kc-t">網站與 AIEO</span><span class="kc-s">讓 AI 讀懂你</span></li><li class="kc kc4"><span class="kc-ico"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="12" y="4" width="24" height="40" rx="4"/><path d="M21 19v10l8-5z"/><path d="M20 39h8"/></svg></span><span class="kc-t">短影音</span><span class="kc-s">企劃與剪輯</span></li></ul>
</div>
</section>
{event_section() if EVENT_LIVE else ""}<section class="hero"><div class="wrap">
  <div>
    <p class="hero-name">AI 應用師　賴俊燐 JunLin</p>
    <h1>幫你把 AI<br>用進每天的工作</h1>
    <p class="lead">想用 AI，卻不知道它能幫你解決什麼？我從你的工作流程出發，陪你學會用 AI、做出真正能用的工具、讓網站被搜尋與 AI 找到，到整個團隊順利導入。</p>
    <ul class="creds">
      <li>白袍人生學院　特助兼 AI 應用師</li>
      <li>前 工研院　課程規劃管理師</li>
      <li>AllPlayer Studio　品牌主持</li>
    </ul>
    <div class="btns"><a class="btn btn-main" href="/services/#ai-tool-consult">預約 AI 工具諮詢</a><a class="btn btn-ghost" href="#help">看我能幫你什麼</a></div>
    <p class="hero-note">1 對 1 諮詢 60 分鐘 NT$500，先找出最適合你的 AI 工具</p>
  </div>
  <div class="hero-visual">
    <p class="tate" aria-hidden="true">交流合作，說不定會有些火花</p>
    <div class="frame"><figure><img src="{PORTRAIT}" alt="賴俊燐（JunLin）個人照" fetchpriority="high"></figure><span class="ph-label">AI 應用師<b>賴俊燐</b></span></div>
  </div>
</div></section>

<section class="sec help" id="help" aria-labelledby="help-h"><div class="wrap">
  <div class="sec-head"><div><p class="eb"><i></i>How I Help</p><h2 id="help-h">這些問題，我可以幫你解決</h2><p>點你最有感的那一個，看看我會怎麼幫你。</p></div><a class="more" href="/services/">全部服務</a></div>
  <ul class="help-grid">{"".join(f'<li><a href="/services/#{aid}"><span class="ico">{ICONS[icon]}</span><span class="help-kw">{esc(kw)}</span><h3>{esc(prob)}</h3><span class="help-sol">{esc(sol)}</span><span class="help-go">{t} {en} →</span></a></li>' for t, en, aid, kw, prob, _, _, sol, icon, _, _ in SERVICES)}</ul>
  <p class="help-note">還不確定需要哪一種？<a href="/services/#ai-tool-consult">先從 1 小時 AI 工具諮詢開始（NT$500）</a></p>
</div></section>

<section class="sec about-blk"><div class="wrap ab-grid">
  <div class="frame ab-ph"><img src="/images/2026/07/20260626_aiteach.jpg" alt="賴俊燐於明志科大 AI 課程現場指導學員" loading="lazy" decoding="async"></div>
  <div>
    <p class="eb"><i></i>About</p>
    <h2>在幕後，把 AI 變成每天用得上的工具</h2>
    <p>從科技業的課程規劃與專案管理，到醫療教育的幕後營運，我習慣站在策略與執行之間：把課程辦好、把流程理順，也把 AI 放進每天的工作裡。</p>
    <a class="tlink" href="/about/">關於我 <span aria-hidden="true">→</span></a>
  </div>
</div></section>

<section class="stats-sec"><div class="wrap"><div class="stats">
  <div><b data-n="{len(posts)}">{len(posts)}</b><span><i class="lg">篇文章與課程心得</i><i class="sm">篇文章</i></span></div>
  <div><b data-n="{len(EPISODES)}">{len(EPISODES)}</b><span><i class="lg">集 SalesWhat 訪談</i><i class="sm">集訪談</i></span></div>
  <div><b data-n="{len(SERVICES)}">{len(SERVICES)}</b><span><i class="lg">大服務：分享、建構、優化、轉型</i><i class="sm">大服務</i></span></div>
</div></div></section>

<section class="sec tint"><div class="wrap">
  <div class="sec-head"><div><p class="eb"><i></i>Journal</p><h2>最新文章</h2><p>課程心得、活動記錄與 AI 應用的觀察。</p></div><a class="more" href="/blog/">全部文章</a></div>
  <div class="cards">{"".join(post_card(p) for p in posts[:6])}</div>
</div></section>

<section class="band"><div class="wrap band-grid band-solo">
  <div>
    <p class="eb light"><i></i>Interview</p>
    <h2>訪談節目</h2>
    <p>AllPlayer Studio 品牌主持，與各領域經營者對談。</p>
    <div class="ep-cards">{"".join(f'<a class="ep-card" href="https://www.youtube.com/watch?v={v}" target="_blank" rel="noopener" aria-label="觀看 SalesWhat {n} {esc(t)}"><span class="ep-thumb"><img src="https://i.ytimg.com/vi/{v}/hqdefault.jpg" alt="SalesWhat {n} {esc(t)} 影片縮圖" loading="lazy" width="480" height="270"><i class="ep-play" aria-hidden="true"></i></span><span class="ep-meta"><span>SalesWhat {n}</span>{esc(t)}</span></a>' for n,t,v in interviews)}</div>
    <a class="btn btn-gold" href="/interview/">全部訪談</a>
  </div>
</div></section>

<section class="sec"><div class="wrap">
  <div class="sec-head"><div><p class="eb"><i></i>Video</p><h2>精選影片</h2><p>2026 明志科大「強化服務業人才韌性計畫」課程紀錄</p></div></div>
  <div class="video"><iframe src="https://www.youtube-nocookie.com/embed/kMBMhw4O6xs" title="2026 明志科大強化服務業人才韌性計畫課程紀錄" loading="lazy" allow="accelerometer; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen></iframe></div>
</div></section>


<section class="sec"><div class="wrap">
  <div class="sec-head"><div><p class="eb"><i></i>Start Here</p><h2>從這裡開始</h2><p>依你的需求，找到合適的合作方式。</p></div></div>
  <div class="routes">{"".join(f'<a class="route" href="{u}"><h3>{t}</h3><p>{d}</p><span class="go">{g}</span></a>' for t,d,g,u in routes)}</div>
</div></section>
"""
    ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "url": SITE + "/",
           "description": DESC, "inLanguage": "zh-TW", "author": {"@id": SITE + "/#person"}}, PERSON_LD,
          *([{"@context": "https://schema.org", "@type": "Event", "name": EVENT["name"], "url": EVENT["url"],
           "image": EVENT["image"], "startDate": EVENT["start"], "endDate": EVENT["end"],
           "eventAttendanceMode": "https://schema.org/OnlineEventAttendanceMode", "eventStatus": "https://schema.org/EventScheduled",
           "location": {"@type": "VirtualLocation", "url": EVENT["url"]},
           "organizer": {"@type": "Organization", "name": EVENT["org"]},
           "performer": {"@id": SITE + "/#person"}, "inLanguage": "zh-TW"}] if EVENT_LIVE else []),
          {"@context": "https://schema.org", "@type": "ItemList", "name": "最新文章", "itemListElement": [
              {"@type": "ListItem", "position": i + 1, "url": SITE + q["path"], "name": q["title"]} for i, q in enumerate(posts[:6])]}]
    write("/", layout(NAME, DESC, body, "/", ld, seo_title=HOME_SEO_TITLE, seo_desc=HOME_SEO_DESC))

# ---------- 一般頁面 ----------
SERVICES = [
    ("分享", "Share", "share", "AI 教育訓練・企業內訓・演講", "你的團隊想用 AI，卻不知道從哪裡學起？",
     "每個人各自摸索、學到的東西零散，AI 最後只停在聊天，沒有真的進到工作裡。",
     "如果大家用同一套方法，從自己的工作開始用 AI，每週能多出多少時間？",
     "透過演講、課程與企業內訓，用真實工作案例講清楚 AI 能做什麼、怎麼開始。",
     "/images/2026/07/service-01.png", ["演講", "企業內訓", "課程規劃", "節目訪談"],
     [("明志科大「強化服務業人才韌性計畫」AI 課程", None),
      ("AllPlayer Studio 品牌主持，SalesWhat 訪談節目", "/interview/")]),
    ("建構", "Build", "build", "AI 自動化流程・客製 AI 工具", "每天有多少時間，花在重複又耗時的工作上？",
     "複製貼上、整理資料、回覆同樣的問題，時間一點一點被吃掉，真正重要的事只能往後排。",
     "如果這些步驟能交給系統自動完成，你會把時間拿去做什麼？",
     "依你的工作流程客製 AI 工具與自動化，把重複步驟交給系統，人專心做判斷。",
     "/images/2026/07/service-02-3.png", ["AI 小工具", "自動化流程", "系統串接"],
     [("短影音人設測驗工具", "/portfolio/"),
      ("Claude 串 GitHub 投票系統", "/portfolio/"),
      ("AI 自動影音剪輯", "/portfolio/")]),
    ("優化", "Optimize", "optimize", "網站建置・SEO／AIEO 優化", "你的網站，客戶搜尋得到嗎？",
     "網站做好了卻沒人看到，Google 搜不到，問 ChatGPT 也找不到你，等於少了一個 24 小時的業務。",
     "如果客戶在搜尋、問 AI 的時候，第一個看到的就是你呢？",
     "從網站架構、內容規劃到 SEO／AIEO，讓 Google 和 AI 都讀得懂你的網站。",
     "/images/2026/07/service-03.png", ["網站建置", "內容規劃", "SEO／AIEO"],
     [("ITI4 企業內部講師孵化器網站建置", "https://iti4.1123junlin.com")]),
    ("轉型", "Transform", "transform", "企業 AI 導入・數位轉型", "買了 AI 工具，團隊真的有在用嗎？",
     "工具導入了，流程卻沒變，大家還是用老方法做事，錢花了，效率沒有跟著上來。",
     "如果 AI 能變成團隊每天的工作習慣，而不是偶爾想到才用的工具呢？",
     "從盤點流程開始，陪團隊導入 AI 工具，建立能持續運作的數位工作模式。",
     "/images/2026/07/service-04-1-1.png", ["流程盤點", "工具導入", "團隊陪跑"],
     [("白袍人生學院：AI 加速行政效率與課程執行", "/about/")]),
]

def services_page():
    cards, jumps = [], []
    for t, en, aid, kw, prob, impl, pay, sol, icon, forms, refs in SERVICES:
        links = "".join(
            (f'<li><a href="{u}"{" target=_blank rel=noopener" if u.startswith("http") else ""}>{esc(n)}</a></li>' if u else f'<li>{esc(n)}</li>') for n, u in refs)
        chips = "".join(f"<li>{esc(f)}</li>" for f in forms)
        jumps.append(f'<li><a href="#{aid}"><b>{esc(prob)}</b><span>{t}｜{esc(kw)} →</span></a></li>')
        cards.append(f"""<section class="svc2" id="{aid}" aria-labelledby="{aid}-h">
  <div class="svc2-top"><span class="ico">{ICONS[icon]}</span><div><p class="svc-name">{t}<span>{en}</span></p></div></div>
  <p class="svc2-kw">{esc(kw)}</p>
  <h2 id="{aid}-h">{esc(prob)}</h2>
  <p class="svc2-impl">{esc(impl)}</p>
  <p class="svc2-pay">{esc(pay)}</p>
  <p class="svc2-label">我能幫你</p>
  <p class="svc2-sol">{esc(sol)}</p>
  <ul class="svc2-forms" aria-label="合作形式">{chips}</ul>
  <div class="svc2-refs"><p class="svc-refs-h">實際案例</p><ul>{links}</ul></div>
</section>""")
    body = f"""<div class="wrap">
<header class="page-head"><h1>服務項目</h1>
<p class="page-lead">你想用 AI，卻還不確定它能幫你解決什麼？先從下面的問題，找到你現在的狀況。</p></header>
<section class="svc-jump" aria-labelledby="jump-h">
  <h2 id="jump-h">這些情況，你遇過幾個？</h2>
  <ul>{"".join(jumps)}</ul>
  <p class="svc-jump-note">還不確定需要哪一種？<a href="#ai-tool-consult">先從 1 小時 AI 工具諮詢開始（NT$500）</a></p>
</section>
<div class="svc2-grid">{"".join(cards)}</div>
<section class="consult" id="ai-tool-consult" aria-labelledby="consult-h">
  <div class="consult-head">
    <p class="consult-eb">1 對 1 諮詢</p>
    <h2 id="consult-h">AI 工具諮詢</h2>
    <p class="consult-lead">AI 工具多到選不完，不知道哪個真的適合自己？用一小時，先看懂你現在怎麼工作，再挑出真正幫得上忙的 AI 工具。</p>
    <p class="consult-price"><b>NT$500</b><span>／60 分鐘</span></p>
  </div>
  <ol class="consult-steps">
    <li><b>檢視你的工作流</b><span>聊聊你每天的工作內容，找出重複、耗時的環節。</span></li>
    <li><b>找出能交給 AI 的地方</b><span>判斷哪些步驟適合用 AI 處理，哪些仍該由人把關。</span></li>
    <li><b>推薦適合的工具</b><span>依你的工作需求，推薦合適的 AI 工具與上手方向。</span></li>
  </ol>
  <div class="consult-fit">
    <p class="svc-refs-h">適合這樣的你</p>
    <ul>
      <li>想用 AI，卻不知道從哪個工具開始</li>
      <li>試過幾個 AI 工具，但沒有真的省到時間</li>
      <li>想幫團隊挑選合適的 AI 工具</li>
    </ul>
  </div>
  <div class="btns"><a class="btn btn-main" href="mailto:{EMAIL}?subject=%E9%A0%90%E7%B4%84%20AI%20%E5%B7%A5%E5%85%B7%E8%AB%AE%E8%A9%A2">寄信預約諮詢</a></div>
</section>
<section class="svc-logic" aria-labelledby="logic-h">
  <h2 id="logic-h">我的設計邏輯</h2>
  <p>不論是哪一種合作，都從你的問題出發，照這條流程把 AI 接進真實工作。</p>
  <div class="flow-box">
  <ol class="flow">
    <li class="fl fl-term"><span>你的問題</span><small>先說清楚要解決什麼</small></li>
    <li class="fl-arrow" aria-hidden="true"></li>
    <li class="fl fl-proc"><span>拆成流程圖</span><small>步驟、工具、限制</small></li>
    <li class="fl-arrow" aria-hidden="true"></li>
    <li class="fl fl-db"><span>資料庫</span><small>課程・文章・知識庫</small></li>
    <li class="fl-arrow" aria-hidden="true"></li>
    <li class="fl fl-proc"><span>AI 與自動化</span><small>一路做到終點</small></li>
    <li class="fl-arrow" aria-hidden="true"></li>
    <li class="fl fl-dec"><span>人的審核</span><small>當責的是人</small></li>
    <li class="fl-arrow" aria-hidden="true"></li>
    <li class="fl fl-term fl-end"><span>能用的工具</span><small>真正落地</small></li>
  </ol>
  </div>
</section>
<section class="svc-cta">
  <h2>想從哪一項開始？</h2>
  <p>來信簡單說明現況與想解決的問題，我會依實際情況評估可行的合作方式。</p>
  <div class="btns"><a class="btn btn-main" href="mailto:{EMAIL}">寄信討論合作</a><a class="btn btn-ghost" href="/faq/">先看常見問題</a></div>
</section>
</div>"""
    ld = [{"@context": "https://schema.org", "@type": "ProfessionalService", "@id": SITE + "/services/#service", "name": NAME, "url": SITE + "/services/",
           "description": DESC, "email": EMAIL, "areaServed": {"@type": "Country", "name": "台灣"}, "founder": {"@id": SITE + "/#person"},
           "knowsAbout": ["AI 應用", "AI 教育訓練", "AI 自動化流程", "SEO", "AIEO", "企業 AI 導入"],
           "hasOfferCatalog": {"@type": "OfferCatalog", "name": "服務項目", "itemListElement": [
               {"@type": "Offer", "url": f"{SITE}/services/#{aid}", "itemOffered": {"@type": "Service", "name": f"{t}：{kw}", "serviceType": kw,
                "description": f"{prob}{sol}", "provider": {"@id": SITE + "/#person"}, "areaServed": "TW"}}
               for t, _, aid, kw, prob, _, _, sol, _, _, _ in SERVICES] + [
               {"@type": "Offer", "price": "500", "priceCurrency": "TWD", "url": SITE + "/services/#ai-tool-consult",
                "itemOffered": {"@type": "Service", "name": "AI 工具諮詢", "serviceType": "AI 工具諮詢",
                 "description": "1 對 1 諮詢 60 分鐘：檢視你的工作流程，找出能交給 AI 的環節，推薦適合的 AI 工具與上手方向。",
                 "provider": {"@id": SITE + "/#person"}}}]}},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
               {"@type": "Question", "name": prob, "acceptedAnswer": {"@type": "Answer",
                "text": f"{impl}{sol}合作形式：{'、'.join(forms)}。"}} for t, _, aid, kw, prob, impl, _, sol, _, forms, _ in SERVICES] + [
               {"@type": "Question", "name": "不確定需要哪一種服務，可以先從哪裡開始？", "acceptedAnswer": {"@type": "Answer",
                "text": "可以先預約 1 對 1 AI 工具諮詢，60 分鐘 NT$500：檢視你的工作流程，找出能交給 AI 的環節，再推薦適合的 AI 工具。"}}]}]
    write("/services/", layout("服務", "AI 教育訓練與企業內訓、客製 AI 工具與自動化流程、網站 SEO／AIEO 優化、企業 AI 導入，以及 1 對 1 AI 工具諮詢（60 分鐘 NT$500）。", body, "/services/", ld))

GALLERY = re.compile(r'(?:<p><img [^>]+></p>\s*){2,}')

def gallery(m):
    imgs = re.findall(r'<img [^>]+>', m.group(0))
    return '<div class="gallery">' + "".join(f'<figure>{i}</figure>' for i in imgs) + '</div>'

def page(stem):
    m = pages[stem]
    body_md = re.sub(r'^# .*\n', '', m["body"], count=1)
    wide = " wide" if stem in ("portfolio", "activities") else ""
    body = f"""<div class="wrap{wide}"><header class="page-head"><h1>{esc(m["title"])}</h1></header>
<article class="prose">{GALLERY.sub(gallery, md(body_md)) if stem == "portfolio" else md(body_md)}</article></div>"""
    ld = []
    desc = {
        "portfolio": "賴俊燐（JunLin）的作品：AI 工具、AI 作圖海報、短影音剪輯、AI 自動影音剪輯、ITI4 網站建置與 Claude 串 GitHub 投票系統。",
        "activities": "賴俊燐（JunLin）參與與主持的活動紀錄：AllPlayer Studio 訪談、白袍人生學院高峰年會、AI 課程教學與志工服務。",
        "interview": "賴俊燐（JunLin）擔任 AllPlayer Studio 品牌主持的 SalesWhat 訪談節目，與餐飲、社福、咖啡、藝術與品牌創辦人對談。",
    }.get(stem, DESC)
    if stem == "about":
        ld = [{"@context": "https://schema.org", "@type": "ProfilePage", "url": SITE + "/about/", "mainEntity": PERSON_LD}]
        desc = "賴俊燐（JunLin），白袍人生學院特助兼AI應用師，協助個人與企業善用AI科技提升效率、打造品牌，推動數位轉型。"
    if stem == "faq":
        qa = re.findall(r'^## (.+?)\n\n(.+?)(?=\n\n## |\Z)', body_md, flags=re.S | re.M)
        ld = [{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q.strip(), "acceptedAnswer": {"@type": "Answer",
             "text": re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', a.strip())}} for q, a in qa]}]
        desc = "關於賴俊燐（JunLin）的背景、服務範圍與合作方式。"
    if stem == "services":
        ld = [{"@context": "https://schema.org", "@type": "ProfessionalService", "name": NAME, "url": SITE + "/services/",
               "email": EMAIL, "areaServed": "TW", "founder": {"@id": SITE + "/#person"}}]
        desc = "分享、建構、優化、轉型：AI 應用講座、客製化 AI 與自動化流程、網站 SEO／AIEO 優化、企業 AI 導入。"
    write(m["path"], layout(m["title"], desc, body, m["path"], ld))


# ---------- 作品頁 ----------
def yt(vid, title, short=True):
    cls = "video short" if short else "video"
    return (f'<div class="{cls}"><iframe src="https://www.youtube-nocookie.com/embed/{vid}" title="{esc(title)}" loading="lazy" '
            f'allow="accelerometer; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen></iframe></div>')

def work_section(title, desc, inner, link=None):
    more = f'<a class="work-link" href="{link[1]}" target="_blank" rel="noopener">{link[0]}</a>' if link else ""
    return f"""<section class="work">
  <header class="work-head"><h2>{title}</h2><p>{desc}</p>{more}</header>
  <div class="work-body">{inner}</div>
</section>"""

def portfolio_page():
    I = "/images/2026/"
    posters = [(I + "07/GZ0720-v6.png", "兒童禮儀班", "招生海報"),
               (I + "07/yang_dm-3.png", "自信攻略：認識自己 × 找到力量", "課程 DM"),
               (I + "07/yang_dm_v0622.png", "大學新鮮人領航營", "活動 DM")]
    poster_html = '<div class="rail">' + "".join(
        f'<figure class="poster"><a href="{s}" target="_blank" rel="noopener"><img src="{s}" alt="{esc(n)}{k}（AI 作圖）"></a>'
        f'<figcaption><strong>{esc(n)}</strong><span>{k}</span></figcaption></figure>' for s, n, k in posters) + '</div>'
    shorts = [("Df6vnXx-F50", "台灣醫用雷射光電學會", "張益豪醫師演講花絮"),
              ("yQOzXy5v3zw", "第四屆企業內部講師孵化器（ITI）", "開業式紀錄"),
              ("sNkUncoSV1w", "2026 直擊張益豪醫師診間", "診間紀錄")]
    shorts_html = '<div class="rail">' + "".join(
        f'<figure class="clip">{yt(v, a)}<figcaption><strong>{esc(a)}</strong><span>{esc(b)}</span></figcaption></figure>' for v, a, b in shorts) + '</div>'
    auto_html = ('<div class="rail one"><figure class="clip">' + yt("JT_kyjvCtNA", "1031 ITI4 第一次上課") +
                 '<figcaption><strong>ITI4 第一次上課</strong><span>AI 自動剪輯</span></figcaption></figure></div>')
    shot = lambda src, alt, href=None: (f'<figure class="shot">' + (f'<a href="{href}" target="_blank" rel="noopener">' if href else "") +
                                         f'<img src="{src}" alt="{esc(alt)}">' + ("</a>" if href else "") + "</figure>")
    sections = [
        work_section("好用工具", "短影音人設測驗：從身分、內容到拍攝資源回答問題，得到你的人設類型、選題方向與執行建議。",
                     shot(I + "10/%E6%88%AA%E5%9C%96-2026-10-19-%E4%B8%8B%E5%8D%882.32.09.png", "短影音人設測驗工具畫面", "https://claude.ai/artifact/3MZqQkkTNkF2ENNWR4sDgs"),
                     ("開始測驗", "https://claude.ai/artifact/3MZqQkkTNkF2ENNWR4sDgs")),
        work_section("AI 作圖", "用 AI 生成的課程招生海報與活動 DM。點圖片可看大圖。", poster_html),
        work_section("短影音剪輯", "活動、課程與診間的直式短影音。", shorts_html),
        work_section("AI 自動影音剪輯", "用 AI 自動完成剪輯的課程紀錄。", auto_html),
        work_section("網站建置", "企業內部講師孵化器 ITI4 的課程網站。",
                     shot(I + "10/image-3.png", "ITI4 網站首頁畫面", "https://iti4.1123junlin.com"),
                     ("前往網站", "https://iti4.1123junlin.com")),
        work_section("Claude 串 GitHub 投票系統", "用 Claude 串接 GitHub 製作的線上投票系統。",
                     shot(I + "11/%E6%88%AA%E5%9C%96-2026-11-05-%E4%B8%8A%E5%8D%8810.57.35.png", "Claude 串 GitHub 投票系統畫面")),
    ]
    body = f"""<div class="wrap">
<header class="page-head"><h1>作品</h1><p class="page-lead">AI 工具、AI 作圖、影音剪輯與網站建置，都是實際做出來、正在使用的作品。</p></header>
<div class="works">{"".join(sections)}</div></div>"""
    write("/portfolio/", layout("作品", "賴俊燐（JunLin）的作品：AI 工具、AI 作圖海報、短影音剪輯、AI 自動影音剪輯、ITI4 網站建置與 Claude 串 GitHub 投票系統。", body, "/portfolio/"))


# ---------- 關於我 ----------
ABOUT_UPDATED = "2026-12-21"
ABOUT_DESC = "賴俊燐（JunLin）是台灣的 AI 應用師，現任白袍人生學院特助兼 AI 應用師，曾任工研院課程規劃管理師。提供 AI 教育訓練、客製 AI 工具與自動化、網站 SEO／AIEO 優化與企業 AI 導入。"
ABOUT_JOBS = [
    ("現職", "白袍人生學院", "特助兼 AI 應用師", ["課程執行", "網站維護", "AI 加速行政效率"],
     "/images/2026/07/20060701-ljl.jpg", "賴俊燐於白袍人生學院擔任特助兼AI應用師", "50% 72%"),
    ("曾任", "財團法人工業技術研究院（工研院）", "課程規劃管理師", ["課程規劃與執行", "參與政府人培計畫"],
     "/images/2026/07/20260102-ljl.jpg", "賴俊燐於財團法人工業技術研究院擔任課程規劃管理師", "50% 60%"),
    ("曾任", "廣運機械股份有限公司", "業務專員", ["產品銷售", "專案管理"],
     "/images/2026/07/20230118-lth.png", "賴俊燐於廣運機械股份有限公司擔任業務專員", "50% 40%"),
]
ABOUT_CERTS = [
    ("Gemini Certified Educator", "Google for Education", "Google AI 教育應用認證，效期 2025 年 9 月至 2028 年 9 月。",
     "/images/2026/07/0713genimi.jpg", "Gemini Certified Educator 認證證書，Google for Education 核發"),
    ("AI 精準個性行銷：全通路商務與 AI 實作應用班", "經濟部商業發展署", "商業服務業 AI 人才培育計畫，培訓 18 小時，委託工研院辦理。",
     "/images/2026/08/AI-Certification-2.jpg", "經濟部商業發展署「AI 精準個性行銷：全通路商務與 AI 實作應用班」培訓證書"),
]
ABOUT_NEWS = "http://www.pacificnews.com.tw/shownews.php?postnewsid=17&titleid=103217"
ABOUT_CSS = """<style>
.abx{padding-bottom:80px}
.abx h2{font-family:var(--serif);font-size:clamp(24px,3vw,30px);line-height:1.45;letter-spacing:.04em;margin:0 0 20px}
.abx section{margin-top:64px;scroll-margin-top:84px}
.abx ul,.abx dl{list-style:none;margin:0;padding:0}
.abx-top{display:grid;grid-template-columns:300px minmax(0,1fr);gap:48px;align-items:start}
.abx-top>img{width:100%;aspect-ratio:4/5;object-fit:cover;object-position:50% 20%;border-radius:14px}
.abx-lead{font-size:20px;line-height:1.8;margin:0 0 20px}
.abx-facts div{display:grid;grid-template-columns:5.5em minmax(0,1fr);gap:12px;padding:12px 0;border-top:1px solid var(--line)}
.abx-facts div:last-child{border-bottom:1px solid var(--line)}
.abx-facts dt{color:var(--sub);font-size:16px}
.abx-facts dd{margin:0;font-size:17px;line-height:1.7}
.abx-svc{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.abx-svc a{display:block;height:100%;background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:18px 20px;text-decoration:none;color:var(--ink)}
.abx-svc a:hover{border-color:var(--sora)}
.abx-svc b{display:block;font-size:18px;line-height:1.6;color:var(--sora-deep)}
.abx-svc span{display:block;font-size:16px;line-height:1.7;color:var(--sub);margin-top:4px}
.abx-row{display:grid;grid-template-columns:220px minmax(0,1fr);gap:28px;align-items:center;padding:20px 0;border-top:1px solid var(--line)}
.abx-row:last-child{border-bottom:1px solid var(--line)}
.abx-row img{width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:10px;background:var(--surface)}
.abx-row img.fit{object-fit:contain;border:1px solid var(--line)}
.abx-row h3{font-size:20px;line-height:1.55;margin:0;font-weight:700}
.abx-row p{margin:2px 0 0;font-size:17px;line-height:1.75}
.abx-row .org{color:var(--sora-deep);font-weight:500}
.abx-when{display:inline-block;font-size:15px;line-height:1.5;padding:2px 12px;border-radius:999px;background:var(--mist);color:var(--sora-deep);margin-bottom:6px}
.abx-list li{padding:16px 0;border-top:1px solid var(--line);font-size:17px;line-height:1.75}
.abx-list li:last-child{border-bottom:1px solid var(--line)}
.abx-list b{display:block;font-size:18px}
.abx-qa h3{font-size:19px;line-height:1.6;margin:24px 0 4px;font-weight:700}
.abx-qa p{margin:0;max-width:40em}
.abx-upd{margin:40px 0 0;font-size:15px;color:var(--sub)}
@media (max-width:760px){
.abx section{margin-top:48px}
.abx-top{grid-template-columns:1fr;gap:24px}
.abx-top>img{aspect-ratio:1/1;order:0}
.abx-lead{font-size:18px}
.abx-svc{grid-template-columns:1fr}
.abx-row{grid-template-columns:112px minmax(0,1fr);gap:16px;align-items:start}
.abx-row h3{font-size:18px}
.abx-row p{font-size:16px}
}
</style>"""

def about_page():
    facts = [
        ("現職", "白袍人生學院 特助兼 AI 應用師"),
        ("曾任", "工研院 課程規劃管理師、廣運機械 業務專員"),
        ("專長", "AI 應用規劃、工作流程自動化、課程規劃與執行、網站 SEO／AIEO"),
        ("主持", '<a href="/interview/">AllPlayer Studio「SalesWhat」訪談節目</a>品牌主持'),
        ("證照", '<a href="#certs">Gemini Certified Educator</a>'),
        ("其他稱呼", "JunLin、Rex（講座與社群使用）"),
    ]
    dl = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in facts)
    svc = "".join(f'<li><a href="/services/#{x[2]}"><b>{esc(x[3])}</b><span>{esc(x[7])}</span></a></li>' for x in SERVICES)
    jobs = "".join(f'<li class="abx-row"><img src="{img}" alt="{esc(alt)}" style="object-position:{pos}" loading="lazy" decoding="async">'
                   f'<div><span class="abx-when">{w}</span><h3>{esc(org)}</h3><p class="org">{esc(role)}</p><p>{"、".join(map(esc, duty))}</p></div></li>'
                   for w, org, role, duty, img, alt, pos in ABOUT_JOBS)
    certs = "".join(f'<li class="abx-row"><a href="{img}" aria-label="看{esc(n)}證書原圖"><img class="fit" src="{img}" alt="{esc(alt)}" loading="lazy" decoding="async"></a>'
                    f'<div><h3>{esc(n)}</h3><p class="org">{esc(org)}</p><p>{esc(d)}</p></div></li>' for n, org, d, img, alt in ABOUT_CERTS)
    qa = [
        ("賴俊燐和 JunLin、Rex 是同一個人嗎？", "是。賴俊燐在網站與品牌上使用 JunLin，在講座與社群帳號使用 Rex。"),
        ("賴俊燐可以提供哪些協助？", "主要有四項：" + "；".join(x[3].replace("・", "、") for x in SERVICES) + "。另有 1 對 1 AI 工具諮詢，60 分鐘 NT$500。"),
        ("要怎麼聯絡賴俊燐？", f"寄信到 {EMAIL}，說明主題、對象、時間與形式即可。"),
    ]
    qah = "".join(f"<h3>{esc(q)}</h3><p>{esc(a)}</p>" for q, a in qa)
    body = f"""{ABOUT_CSS}<div class="wrap abx"><header class="page-head"><h1>關於賴俊燐（JunLin）</h1></header>
<div class="abx-top"><img src="{PORTRAIT}" alt="賴俊燐（JunLin）個人照" fetchpriority="high">
<div><p class="abx-lead"><strong>賴俊燐（JunLin）是台灣的 AI 應用師</strong>，協助個人與企業把 AI 變成每天真正能用的工具。</p>
<dl class="abx-facts">{dl}</dl></div></div>
<section aria-labelledby="ab-svc"><h2 id="ab-svc">我可以協助什麼</h2><ul class="abx-svc">{svc}</ul></section>
<section aria-labelledby="ab-job"><h2 id="ab-job">職涯經歷</h2><ul>{jobs}</ul></section>
<section id="certs" aria-labelledby="ab-cert"><h2 id="ab-cert">認證與證照</h2><ul>{certs}</ul></section>
<section aria-labelledby="ab-pub"><h2 id="ab-pub">教學、主持與媒體報導</h2><ul class="abx-list">
<li><b>AI 課程教學</b>明志科大「強化服務業人才韌性計畫」，2026 年 6 月。</li>
<li><b>訪談節目主持</b>AllPlayer Studio「SalesWhat」，與各領域經營者對談。<a href="/interview/">看訪談</a></li>
<li><b>媒體報導</b>《太平洋日報》2026 年 9 月 30 日報導第三屆 TEDxRenaiRoad，賴俊燐為志工團隊成員。<a href="{esc(ABOUT_NEWS)}" target="_blank" rel="noopener">看報導</a>、<a href="/images/2026/10/TEDx%E6%96%B0%E8%81%9E%E5%A0%B1%E5%B0%8E.jpg">看報紙版面</a></li></ul></section>
<section class="abx-qa" aria-labelledby="ab-qa"><h2 id="ab-qa">常被問到的問題</h2>{qah}</section>
<p class="abx-upd">最後更新：<time datetime="{ABOUT_UPDATED}">{zh_date(ABOUT_UPDATED)}</time></p></div>"""
    person = {k: v for k, v in PERSON_LD.items() if k != "@context"}
    person.update({
        "alternateName": PERSON_LD["alternateName"] + ["Rex"], "description": ABOUT_DESC,
        "hasCredential": [{"@type": "EducationalOccupationalCredential", "name": n, "description": d, "credentialCategory": c,
                           "recognizedBy": {"@type": "Organization", "name": org}}
                          for (n, org, d, _, _), c in zip(ABOUT_CERTS, ("certification", "certificate"))],
        "subjectOf": {"@type": "NewsArticle", "url": ABOUT_NEWS, "headline": "舞台內外散發築夢的光芒", "datePublished": "2026-09-30",
                      "publisher": {"@type": "Organization", "name": "太平洋日報"}},
    })
    ld = [{"@context": "https://schema.org", "@type": "ProfilePage", "url": SITE + "/about/", "name": "關於賴俊燐（JunLin）",
           "inLanguage": "zh-Hant-TW", "dateModified": ABOUT_UPDATED + "T00:00:00+08:00", "mainEntity": person}]
    write("/about/", layout("關於賴俊燐（JunLin）", ABOUT_DESC, body, "/about/", ld))


# ---------- 訪談頁 ----------
EPISODES = [
    ("#026", "筑今數位設計創辦人－游思潔 Jacy", "lpTH51mgbzg"),
    ("#025", "氣象權威－李富城", "BMgLp5gbr70", ("閱讀專訪心得", "/2026/07/16/allplayer-studio-saleswhat/")),
    ("#024", "寵秘生技&食亨董事長－蕭毓君", "YeDpXmgTSPg"),
    ("#023", "華書慈善基金會執行長&跨領域教育實踐者－譚雅云", "BcCUw3lOWVs"),
    ("#022", "HOOTERS TAIWAN二代&老撈麻辣鍋共同創辦人－劉昶志", "uPSdFcxzD5o"),
    ("#021", "長穩社福慈善基金會執行長－Sigrid", "AqU385sOvrM"),
    ("#020", "嗜甜咖啡烘焙所負責人－林哲正", "k1x-zkzudY8"),
    ("#019", "調色師 feat. 視覺藝術家－PAUL HANRAHAN 安保羅", "r4GcCkddxCA"),
    ("#018", "知覺優格創辦人－蕭子翔", "UHC4IbZKYEM"),
]

# 放在「想合作、邀請演講…」聯絡區塊下方，只出現在訪談頁
GUEST_INFO = """<section class="guest" id="guest"><div class="wrap">
  <h2 class="eps-h">來賓受邀訪談說明</h2>
  <dl class="guest-list">
    <div><dt>合作方式</dt><dd>互惠合作，不提供車馬費及通告費</dd></div>
    <div><dt>錄製時間</dt><dd>一般安排在平日晚上 7 點，假日時間可另行安排</dd></div>
    <div><dt>錄製長度</dt><dd>錄製約 1.5 小時，剪輯輸出約 1 小時的影片</dd></div>
    <div><dt>輸出規格</dt><dd>YouTube 影片 1 支、Reels 3 支</dd></div>
    <div><dt>曝光平台</dt><dd><ul><li><a href="https://www.youtube.com/@allplayer282" target="_blank" rel="noopener">AllPlayer Studio 官方 YouTube 頻道</a></li><li><a href="https://www.instagram.com/allplayer_studio/" target="_blank" rel="noopener">AllPlayer Studio Instagram</a></li><li><a href="https://www.instagram.com/lailai.rex/" target="_blank" rel="noopener">俊燐個人 Instagram</a></li></ul></dd></div>
    <div><dt>錄製地點</dt><dd><a href="https://maps.app.goo.gl/SxRnRzPTgZWQPG8d7" target="_blank" rel="noopener">AllPlayer Studio（Google 地圖）</a><br>台北市大安區通化街 143 巷 30 號</dd></div>
    <div class="wide"><dt>交通資訊</dt><dd><ul><li>捷運信義安和站：步行約 10 分鐘，沿通化街直走，左轉進 143 巷</li><li>捷運六張犁站：步行約 13 分鐘</li><li>開車：基隆路二段一帶有停車場</li></ul></dd></div>
    <div class="wide"><dt>訪綱說明</dt><dd><ol><li>簡單自我介紹或公司介紹</li><li>分享職涯經歷</li><li>自己的小故事</li><li>想分享給大家的好康</li></ol><p>放心，Rex 具有 15 年以上的演講、主持或訪談經歷，會順利地引導你。</p></dd></div>
  </dl>
</div></section>
"""

def interview_page():
    links = [("官網", "https://www.allplayerstudio.com/"), ("Facebook", "https://www.facebook.com/AllPlayerStudio/"),
             ("Instagram", "https://www.instagram.com/allplayer_studio/")]
    def ep(n, g, v, rel=None):
        more = f'<a class="ep-rel" href="{rel[1]}">{rel[0]}</a>' if rel else ""
        return (f'<figure class="ep">{yt(v, f"[SalesWhat] {n} {g}", short=False)}'
                f'<figcaption><span class="ep-no">SalesWhat {n}</span><strong>{esc(g)}</strong>{more}</figcaption></figure>')
    eps = "".join(ep(*e) for e in EPISODES)
    body = f"""<div class="wrap">
<header class="page-head"><h1>訪談</h1></header>
<section class="show">
  <img class="show-logo" src="/images/2026/07/allplayer_studio-logo.jpg" alt="AllPlayer Studio 品牌標誌">
  <div class="show-info">
    <h2>AllPlayer Studio 品牌主持</h2>
    <p>擔任 AllPlayer Studio 品牌主持，在 SalesWhat 訪談節目中與各領域經營者對談。</p>
    <ul class="show-links">{"".join(f'<li><a href="{u}" target="_blank" rel="noopener">{n}</a></li>' for n, u in links)}</ul>
  </div>
</section>
<section class="eps-sec">
  <h2 class="eps-h">SalesWhat 訪談節目</h2>
  <div class="eps">{eps}</div>
</section>
</div>"""
    write("/interview/", layout("訪談", "賴俊燐（JunLin）擔任 AllPlayer Studio 品牌主持的 SalesWhat 訪談節目，與餐飲、社福、咖啡、藝術與品牌創辦人對談。", body, "/interview/", after_cta=GUEST_INFO))

# ---------- 文章 ----------
def faq_pairs(text):
    """從文章的「常見問題」段落取出問答，給 FAQPage 結構化資料用。"""
    m = re.search(r'^## [^\n]*常見問題[^\n]*\n(.*?)(?=^## |\Z)', text, flags=re.S | re.M)
    if not m:
        return []
    pairs = []
    for q, a in re.findall(r'^### (.+?)\n+(.+?)(?=^### |\Z)', m.group(1), flags=re.S | re.M):
        a = re.sub(r'\*[^*\n]*\*\s*$', '', a.strip()).strip()
        a = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', a)
        a = re.sub(r'[*_`>]', '', a).strip()
        if a:
            pairs.append((q.strip(), re.sub(r'\s*\n\s*', ' ', a)))
    return pairs

SKIP_TOC = ("延伸閱讀", "參考來源", "參考與延伸閱讀")

def split_list(s):
    return [x.strip() for x in re.split(r'[,，、]', s or "") if x.strip()]

FAQ_H2 = re.compile(r'(<h2 id="[^"]*">[^<]*常見問題[^<]*</h2>)(.*?)(?=<h2 |\Z)', re.S)

def faq_accordion(content):
    """文章的「常見問題」段落：每個問題收合起來，點開才看到答案。"""
    def conv(m):
        head, rest = m.group(1), m.group(2)
        parts = re.split(r'<h3 id="[^"]*">(.*?)</h3>', rest)
        if len(parts) < 3:
            return m.group(0)
        items = "".join(f'<details><summary>{q}</summary><div class="faq-a">{a.strip()}</div></details>'
                        for q, a in zip(parts[1::2], parts[2::2]))
        return f'<section class="faq">{head}{parts[0].strip()}{items}</section>'
    return FAQ_H2.sub(conv, content)

def cite_section(p):
    """引用本文：每種格式旁邊都有「複製」按鈕。"""
    url, t, y = SITE + p["path"], p["title"], p["d"][:4]
    ld = json.dumps({"@context": "https://schema.org", "@type": "BlogPosting", "headline": t,
                     "author": {"@type": "Person", "name": PERSON}, "datePublished": p["d"], "url": url},
                    ensure_ascii=False, separators=(",", ":"))
    rows = [
        ("內文引用句", f"本文引用白袍人生學院特助兼 AI 應用師{PERSON}（JunLin）的個人網站文章〈{t}〉：{url}"),
        ("純文字", f"{PERSON}（{y}）。{t}。{NAME}。{url}"),
        ("Markdown", f"[{t}]({url})（{PERSON}，{NAME}，{y}）"),
        ("HTML", f'<a href="{url}">{t}</a>（{PERSON}，{NAME}，{y}）'),
        ("JSON-LD（結構化資料）", ld),
    ]
    rh = "".join(f'<div class="cite-row"><div class="cite-row-head"><span class="cite-label">{esc(k)}</span>'
                 f'<button type="button" class="cite-copy">複製</button></div><pre class="cite-value">{esc(v)}</pre></div>'
                 for k, v in rows)
    return (f'<section class="cite-article" aria-labelledby="cite-h"><h2 id="cite-h">引用本文</h2>'
            f'<p class="cite-note">歡迎轉載或引用本文觀點，請註明出處並附上原文連結。以下格式可直接複製使用；也歡迎來信告知您的引用，讓好內容互相串連。</p>{rh}</section>')

CITE_JS = """<script>document.querySelectorAll('.cite-copy').forEach(function(b){b.addEventListener('click',function(){var t=b.closest('.cite-row').querySelector('.cite-value').textContent;function ok(){b.textContent='已複製';setTimeout(function(){b.textContent='複製'},1600)}function fb(){var a=document.createElement('textarea');a.value=t;a.style.position='fixed';a.style.opacity='0';document.body.appendChild(a);a.select();try{document.execCommand('copy');ok()}catch(e){}a.remove()}if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(t).then(ok,fb)}else{fb()}})})</script>"""

def consult_box(p):
    """文末的 AI 工具諮詢入口：文章 front matter 有 consult_title 才顯示"""
    if not p.get("consult_title"):
        return ""
    return (f'<aside class="post-consult" aria-label="AI 工具諮詢"><p class="pc-t">{esc(p["consult_title"])}</p>'
            f'<p>{esc(p["consult_text"])}</p>'
            f'<p class="pc-m">1 對 1 AI 工具諮詢｜60 分鐘 NT$500</p>'
            f'<a class="btn btn-main" href="/services/#ai-tool-consult">看 AI 工具諮詢</a></aside>')

def post(p):
    feat = p.get("featured_image", "").replace("https://1123junlin.com/wp-content/uploads/", "/images/")
    content = faq_accordion(md(p["body"]))
    box = consult_box(p)
    ref = re.search(r'<h2 id="[^"]*">參考來源', content)
    shown = content[:ref.start()] + box + content[ref.start():] if box and ref else content + box
    tags = split_list(p.get("tags"))
    tagrow = f'<ul class="post-tags" aria-label="文章標籤">{"".join(f"<li>{esc(t)}</li>" for t in tags)}</ul>' if tags else ""
    aud = f'<p class="meta aud">對象：{esc(p["audience"])}</p>' if p.get("audience") else ""
    heads = [(i, re.sub(r'<[^>]+>', '', h)) for i, h in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', content)]
    toc = "".join(f'<li><a href="#{i}">{h}</a></li>' for i, h in heads if not h.startswith(SKIP_TOC))
    updated = p.get("updated")
    upd = f'<span class="upd">更新於 <time datetime="{updated}">{zh_date(updated)}</time></span>' if updated else ""
    hero = (f'<figure class="post-hero"><img src="{p["hero_image"]}" alt="{esc(p.get("hero_caption",""))}" width="1200" height="630" decoding="async"><figcaption>{brand_link(esc(p.get("hero_caption","")))}</figcaption></figure>' if p.get("hero_image") else "")
    summary = f'<section class="tldr" aria-label="重點摘要"><p class="tldr-h">重點摘要</p><p>{esc(p.get("description",""))}</p></section>' if p.get("description") else ""
    tocbox = f'<nav class="toc" aria-label="本文目錄"><details open><summary>本文目錄</summary><ol{' class="toc-num"' if any(re.match(r'\d+\. ', h) for _, h in heads) else ''}>{toc}</ol></details></nav>' if len(heads) >= 3 else ""
    body = f"""<div class="wrap"><header class="page-head">
<p class="crumb"><a href="/">首頁</a> › <a href="/blog/">文章</a> › {esc(p.get("category",""))}</p>
{tagrow}<h1>{esc(p["title"])}</h1>
<p class="meta"><time datetime="{p["date"]}">{zh_date(p["d"])}</time>{upd}<span class="tag">{esc(p.get("category",""))}</span>　作者 <a href="/about/" rel="author">{PERSON}（JunLin）</a></p>
{aud}</header>
<div class="post-top">{summary}{tocbox}</div>{hero}
<article class="prose">{shown}{cite_section(p)}</article>{CITE_JS}
<aside class="author" aria-label="作者介紹">
<img src="{PORTRAIT}" alt="{PERSON}（JunLin）" loading="lazy">
<div><p class="author-h">作者　<a href="/about/" rel="author">{PERSON}（JunLin）</a></p>
<p>白袍人生學院特助兼 AI 應用師，曾任財團法人工業技術研究院課程規劃管理師。專注 AI 應用規劃、課程執行、網站維護與行政流程優化。</p>
<p class="author-links"><a href="/about/">完整經歷</a><a href="/services/">服務項目</a><a href="/blog/">更多文章</a></p></div>
</aside></div>"""
    img = feat or first_img(p["body"])
    text_only = re.sub(r'<[^>]+>', '', content)
    art = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["title"],
           "datePublished": p["date"], "dateModified": (updated + "T00:00:00+08:00") if updated else p["date"],
           "inLanguage": "zh-TW", "url": SITE + p["path"],
           "mainEntityOfPage": {"@type": "WebPage", "@id": SITE + p["path"]},
           "description": p.get("description", ""),
           "author": {"@type": "Person", "@id": SITE + "/#person", "name": PERSON, "url": SITE + "/about/"},
           "publisher": {"@type": "Person", "@id": SITE + "/#person", "name": PERSON},
           "articleSection": p.get("category", ""), "wordCount": len(re.sub(r'\s', '', text_only)),
           "isPartOf": {"@type": "Blog", "name": NAME, "url": SITE + "/blog/"}}
    if img:
        art["image"] = SITE + img
    if tags:
        art["keywords"] = tags
    if p.get("audience"):
        art["audience"] = {"@type": "Audience", "audienceType": p["audience"]}
    ld = [art]
    qa = faq_pairs(p["body"])
    if qa:
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]})
    write(p["path"], layout(p["title"], p.get("description", DESC), body, p["path"], ld, p.get("share_image") or img, "article",
                            seo_title=p.get("seo_title"), seo_desc=p.get("seo_description")))

CAT_INFO = {
    "活動記錄": ("EVENTS", "課程、講座與活動的心得紀錄"),
    "知識觀點": ("INSIGHTS", "AI 應用、工具與實用資訊整理"),
    "生活": ("LIFE", "工作之外的體驗與觀察"),
    "講座授課": ("TALKS", "我主講的講座、直播與課程"),
}

def blog():
    from collections import Counter
    cnt = Counter(p.get("category", "") for p in posts)
    cats = "".join(
        f'<button type="button" class="acat" data-cat="{esc(c)}"><span class="acat-en">{CAT_INFO.get(c, ("", ""))[0]}</span>'
        f'<span class="acat-t">{esc(c)}</span><span class="acat-d">{CAT_INFO.get(c, ("", ""))[1]}</span><span class="acat-n">{n} 篇 →</span></button>'
        for c, n in sorted(cnt.items(), key=lambda x: -x[1]) if c)
    items = []
    for p in posts:
        img = p.get("featured_image", "").replace("https://1123junlin.com/wp-content/uploads/", "/images/") or first_img(p["body"])
        fit = ' class="fit"' if p.get("cover_fit") == "contain" else ""
        ph = f'<span class="ai-ph"><img src="{img}" alt=""{fit} loading="lazy" decoding="async"></span>' if img else ""
        upd = f'<span>・更新：{p["updated"][:10].replace("-", "/")}</span>' if p.get("updated") else ""
        q = esc((p["title"] + " " + p.get("description", "") + " " + p.get("category", "")).lower())
        items.append(f'<li class="aitem" data-cat="{esc(p.get("category",""))}" data-q="{q}"><a href="{p["path"]}">{ph}'
                     f'<span class="ai-b"><span class="ai-meta"><b>{esc(p.get("category",""))}</b><span>・發布：{p["d"].replace("-", "/")}</span>{upd}</span>'
                     f'<span class="ai-t">{esc(p["title"])}</span><span class="ai-d">{esc(p.get("description",""))}</span></span></a></li>')
    body = f"""<section class="art-hero"><div class="wrap">
<p class="eb light"><i></i>Journal｜文章總覽</p>
<h1>把每一次學習，<em>寫成能分享的筆記</em></h1>
<p class="art-sub">從課程心得到 AI 應用整理，選一個分類，或直接搜尋。</p>
<label class="art-search"><span>搜尋全部 {len(posts)} 篇文章</span>
<input type="search" id="aq" placeholder="例如：AI、課程心得、白袍人生學院" autocomplete="off"></label>
</div></section>
<section class="art-cats"><div class="wrap"><div class="acats">{cats}</div></div></section>
<section class="art-list"><div class="wrap">
<div class="al-head"><div><h2 id="al-title">全部文章</h2><p>依發布時間，由新到舊</p></div><p class="al-count" id="al-count">共 {len(posts)} 篇</p></div>
<p class="al-reset" id="al-reset" hidden><button type="button">✕ 清除篩選，看全部文章</button></p>
<ul class="aitems" id="aitems">{"".join(items)}</ul>
<p class="al-empty" id="al-empty" hidden>找不到相關文章，換個關鍵字試試。</p>
<nav class="al-pager" id="al-pager" aria-label="文章分頁"></nav>
</div></section>
<script>(function(){{
var PER=10,page=1,cat="",q="",list=[].slice.call(document.querySelectorAll(".aitem")),
pager=document.getElementById("al-pager"),cnt=document.getElementById("al-count"),ttl=document.getElementById("al-title"),
empty=document.getElementById("al-empty"),reset=document.getElementById("al-reset"),inp=document.getElementById("aq"),
cats=[].slice.call(document.querySelectorAll(".acat"));
function render(){{
 var hit=list.filter(function(li){{return (!cat||li.dataset.cat===cat)&&(!q||li.dataset.q.indexOf(q)>-1);}});
 var pages=Math.max(1,Math.ceil(hit.length/PER)); if(page>pages)page=pages;
 list.forEach(function(li){{li.hidden=true;}});
 hit.slice((page-1)*PER,page*PER).forEach(function(li){{li.hidden=false;}});
 cnt.textContent="共 "+hit.length+" 篇"+(pages>1?"・第 "+((page-1)*PER+1)+"–"+Math.min(page*PER,hit.length)+" 篇":"");
 ttl.textContent=cat?cat:(q?"搜尋結果":"全部文章");
 empty.hidden=hit.length>0; reset.hidden=!(cat||q);
 cats.forEach(function(b){{b.classList.toggle("on",b.dataset.cat===cat);}});
 var h="";
 if(pages>1){{
  h+='<button type="button" data-p="'+(page-1)+'"'+(page<2?" disabled":"")+'>← 上一頁</button><span class="pg-n">';
  for(var i=1;i<=pages;i++)h+='<button type="button" data-p="'+i+'"'+(i===page?' class="on" aria-current="page"':'')+'>'+i+'</button>';
  h+='</span><button type="button" data-p="'+(page+1)+'"'+(page>=pages?" disabled":"")+'>下一頁 →</button>';
 }}
 pager.innerHTML=h;
}}
pager.addEventListener("click",function(e){{var b=e.target.closest("button[data-p]");if(!b||b.disabled)return;page=+b.dataset.p;render();document.getElementById("al-title").scrollIntoView({{behavior:"smooth",block:"start"}});}});
cats.forEach(function(b){{b.addEventListener("click",function(){{cat=(cat===b.dataset.cat)?"":b.dataset.cat;page=1;render();ttl.scrollIntoView({{behavior:"smooth",block:"start"}});}});}});
inp.addEventListener("input",function(){{q=inp.value.trim().toLowerCase();page=1;render();}});
reset.querySelector("button").addEventListener("click",function(){{cat="";q="";inp.value="";page=1;render();}});
render();
}})();</script>"""
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "文章總覽", "url": SITE + "/blog/",
           "mainEntity": {"@type": "ItemList", "itemListElement": [
               {"@type": "ListItem", "position": i + 1, "url": SITE + q["path"], "name": q["title"]} for i, q in enumerate(posts)]}}]
    write("/blog/", layout("文章總覽", "賴俊燐（JunLin）的課程心得、活動記錄與 AI 應用觀察，可依分類瀏覽或搜尋。", body, "/blog/", ld))

# ---------- 圖片（縮圖壓縮，檔名與路徑不變） ----------
def images():
    from PIL import Image, ImageOps
    src, dst = SRC / "images", OUT / "images"
    for f in src.rglob("*"):
        if not f.is_file() or f.name.startswith("."):
            continue
        t = dst / f.relative_to(src)
        t.parent.mkdir(parents=True, exist_ok=True)
        if t.exists() and t.stat().st_mtime >= f.stat().st_mtime:
            continue
        try:
            im = ImageOps.exif_transpose(Image.open(f))
            if max(im.size) > 1800:
                im.thumbnail((1800, 1800))
            fmt = (im.format or Image.open(f).format or "").upper()
            ext = f.suffix.lower()
            if ext in (".jpg", ".jpeg"):
                im.convert("RGB").save(t, "JPEG", quality=82, optimize=True, progressive=True)
            elif ext == ".png":
                im.save(t, "PNG", optimize=True)
            elif ext == ".webp":
                im.save(t, "WEBP", quality=82)
            else:
                shutil.copy2(f, t)
            if t.stat().st_size > f.stat().st_size:
                shutil.copy2(f, t)
            for w in VARIANTS:
                if im.width > w * 1.2 and ext in (".jpg", ".jpeg", ".png", ".webp"):
                    v = im.copy(); v.thumbnail((w, w * 10))
                    vt = t.with_name(f"{t.stem}-{w}w{t.suffix}")
                    if ext == ".png":
                        v.save(vt, "PNG", optimize=True)
                    elif ext == ".webp":
                        v.save(vt, "WEBP", quality=80)
                    else:
                        v.convert("RGB").save(vt, "JPEG", quality=80, optimize=True, progressive=True)
        except Exception:
            shutil.copy2(f, t)

# ---------- 其他 ----------
def extras():
    urls = ["/"] + [pages[s]["path"] for s in PAGE_ORDER] + ["/blog/"] + [p["path"] for p in posts]
    sm = "".join(f"<url><loc>{SITE}{u}</loc></url>" for u in urls)
    (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>', encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    llms = [f"# {NAME}", "", f"> {DESC}。", "",
            "## 服務"] + [f"- [{t}：{kw}]({SITE}/services/#{aid})：{prob}{sol}" for t, _, aid, kw, prob, _, _, sol, _, _, _ in SERVICES] + \
           [f"- [AI 工具諮詢]({SITE}/services/#ai-tool-consult)：1 對 1 諮詢 60 分鐘 NT$500，檢視你的工作流程，推薦適合的 AI 工具。", "",
            "## 頁面"] + [f"- [{pages[s]['title']}]({SITE}{pages[s]['path']})" + (f"：{ABOUT_DESC}" if s == "about" else "") for s in PAGE_ORDER] + \
           ["", "## 文章"] + [f"- [{p['title']}]({SITE}{p['path']})：{p.get('description','')}" for p in posts]
    (OUT / "llms.txt").write_text("\n".join(llms) + "\n", encoding="utf-8")
    for old_path, new_path in REDIRECTS.items():
        f = OUT / old_path.strip("/") / "index.html"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(f'<!doctype html><html lang="zh-Hant-TW"><head><meta charset="utf-8"><title>頁面已搬移</title>'
                     f'<link rel="canonical" href="{SITE}{new_path}"><meta name="robots" content="noindex">'
                     f'<meta http-equiv="refresh" content="0; url={new_path}"></head>'
                     f'<body><p>這個頁面已搬到 <a href="{new_path}">{SITE}{new_path}</a></p></body></html>', encoding="utf-8")
    (OUT / "CNAME").write_text("1123junlin.com\n", encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    (OUT / "favicon.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><circle cx="32" cy="32" r="30" fill="#3F7A9B"/><text x="32" y="43" text-anchor="middle" font-family="serif" font-size="30" fill="#fff">俊</text></svg>', encoding="utf-8")
    body = '<div class="wrap"><header class="page-head"><h1>找不到這個頁面</h1><p class="meta">網址可能已經變更。可以從<a href="/">首頁</a>或<a href="/blog/">文章列表</a>找找看。</p></header></div>'
    (OUT / "404.html").write_text(layout("找不到頁面", "這個頁面不存在或網址已變更，請從 JunLin｜AI 首頁或文章列表繼續瀏覽。", body, "/404.html"), encoding="utf-8")
    shutil.copytree(ROOT / "assets", OUT / "assets", dirs_exist_ok=True)

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for f in OUT.iterdir():
        if f.name != "images":
            shutil.rmtree(f) if f.is_dir() else f.unlink()
    images()
    home()
    for s in PAGE_ORDER:
        page(s)
    about_page()
    services_page()
    portfolio_page()
    interview_page()
    blog()
    for p in posts:
        post(p)
    extras()
    print(f"完成：首頁、{len(PAGE_ORDER)+1} 個頁面、{len(posts)} 篇文章 → docs/")
