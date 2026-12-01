#!/usr/bin/env python3
"""
Sinh toàn bộ website tĩnh Lixi88 (HTML + sitemap.xml + robots.txt + 404 + _headers).

Cách dùng:
    python3 build.py https://ten-mien-cua-ban.com

Chỉ cần đổi tên miền ở tham số trên rồi chạy lại; canonical, Open Graph, JSON-LD,
sitemap và robots sẽ tự cập nhật theo đúng tên miền. Sửa link đăng ký/đăng nhập
ở phần CONFIG bên dưới rồi chạy lại là mọi trang đều đổi theo.
"""
import datetime
import html
import json
import os
import re
import sys

ROOT = os.environ.get("OUT_DIR") or os.path.dirname(os.path.abspath(__file__))
NOINDEX_ALL = bool(os.environ.get("NOINDEX_ALL"))  # bản xem thử cho khách: không cho Google lập chỉ mục

# =========================== CONFIG ===========================
SITE = (sys.argv[1] if len(sys.argv) > 1 else os.environ.get("SITE_URL", "https://lixiblog.com")).rstrip("/")
BRAND = "Lixi88"
REG = "https://lxapp.xyz?linkId=1111532"
LOGINS = ["http://lixi88mb.com", "http://lixi88fpt.com", "http://lixi88pop.com"]
TELE = "https://t.me/+UUUrRS-TeKFmMTg1"
TODAY = datetime.date.today().isoformat()
YEAR = datetime.date.today().year
EXT = 'target="_blank" rel="nofollow sponsored noopener"'
# ==============================================================

PAGES = {
    "home": {"path": "/", "nav": "Lixi88"},
    "about": {"path": "/gioi-thieu-lixi88/", "nav": "Giới thiệu"},
    "register": {"path": "/dang-ky-lixi88/", "nav": "Hướng dẫn đăng ký"},
    "deposit": {"path": "/nap-tien-lixi88/", "nav": "Hướng dẫn nạp"},
    "withdraw": {"path": "/rut-tien-lixi88/", "nav": "Hướng dẫn rút"},
    "contact": {"path": "/lien-he-lixi88/", "nav": "Liên hệ"},
}

TOKENS = {
    "[[REG]]": REG, "[[L1]]": LOGINS[0], "[[L2]]": LOGINS[1], "[[L3]]": LOGINS[2], "[[EXT]]": EXT,
    "[[P_HOME]]": "/", "[[P_ABOUT]]": PAGES["about"]["path"], "[[P_REG]]": PAGES["register"]["path"],
    "[[P_DEP]]": PAGES["deposit"]["path"], "[[P_WD]]": PAGES["withdraw"]["path"], "[[P_CT]]": PAGES["contact"]["path"],
}


def tok(s):
    for k, v in TOKENS.items():
        s = s.replace(k, v)
    return s


def esc(s):
    return html.escape(s, quote=True)


def url(path):
    return SITE + path


# ---------------------------------------------------------------- reusable blocks (Flatsome markup)
TH = "/assets/theme"
TODAY_D = datetime.date.today()


# ---- ảnh responsive: /assets/img/<tên>-<rộng>.webp (tạo bởi script resize, xem HINH-ANH.md)
IMG = {'hero-pc': (1783, 882, [640, 960, 1280, 1783]), 'hero-mb': (1254, 1254, [480, 750, 1254]), 'b-dang-ky': (1774, 887, [400, 800, 1200, 1774]), 'b-nap-dau': (1774, 887, [400, 800, 1200, 1774]), 'b-xo-so': (1774, 887, [400, 800, 1200, 1774]), 'b-ca-cao-boi': (1774, 887, [400, 800, 1200, 1774]), 'b-hero-pc': (1783, 882, [400, 800, 1200, 1783]), "promo-100k": (1600, 256, [480, 800, 1200, 1600]), "promo-rut": (1120, 174, [480, 800, 1120]), "promo-88k": (1127, 200, [480, 800, 1127]), "promo-uu-dai": (1774, 887, [400, 800, 1200, 1774]), "form-dang-ky": (821, 563, [480, 821])}
ALT = {
    "b-dang-ky": "Khuyến mãi đăng ký Lixi88 nhận +188K cho người mới tham gia",
    "b-nap-dau": "Khuyến mãi nạp đầu Lixi88 tặng thưởng đến 18.888.888 VND",
    "b-ca-cao-boi": "Chơi bắn cá Lixi88 – top game săn cá hot nhất hiện nay",
    "b-hero-pc": "Nhà cái Lixi88 mạnh về xổ số Bắc Trung Nam – khuyến mãi lớn, tặng 15% tiền nạp",
    "b-xo-so": "Đánh giá xổ số Lixi88 – dự đoán minh bạch và an toàn",
    "promo-100k": "Lixi88 miễn phí tân thủ 100K – tham gia ngay, nhận ưu đãi lớn",
    "promo-rut": "Lixi88 hỗ trợ rút tiền 100% – game bài, thể thao, casino",
    "promo-88k": "Ưu đãi tân thủ Lixi88 – tặng tân thủ 88K",
    "form-dang-ky": "Giao diện form đăng ký tài khoản Lixi88: số điện thoại, tên đăng nhập, mật khẩu đăng nhập, mật khẩu rút tiền, mã giới thiệu 1111532 và nút Đăng Ký",
    "promo-uu-dai": "Ưu đãi hấp dẫn tại Lixi88: thưởng nạp đầu, thưởng thể thao tuần, thưởng slot và bắn cá, hoàn trả định kỳ, quyền lợi VIP",
}


def srcset(name):
    w, h, ws = IMG[name]
    return ", ".join(f"/assets/img/{name}-{x}.webp {x}w" for x in ws)


def pic(name, sizes, alt, cls="", lazy=True, prio=False):
    w, h, ws = IMG[name]
    a = ' fetchpriority="high"' if prio else (' loading="lazy"' if lazy else "")
    c = f' class="{cls}"' if cls else ""
    return (f'<img{c} src="/assets/img/{name}-{ws[min(1, len(ws) - 1)]}.webp" srcset="{srcset(name)}" sizes="{sizes}" '
            f'width="{w}" height="{h}" alt="{esc(alt)}" decoding="async"{a}>')


def go(href, cls=""):
    return f'href="{href}" {EXT}'


def promo(name, href, alt=None, cls="", sizes="(max-width: 849px) 94vw, 1000px", lazy=True):
    """Banner ảnh trong suốt + hiệu ứng (nổi, bóng sáng quét ngang) dẫn tới link affiliate."""
    t = alt or ALT[name]
    return (f'<a class="promo-card {cls}" href="{href}" {EXT} aria-label="{esc(t)}">'
            f'{pic(name, sizes, t, "", lazy)}<span class="shine" aria-hidden="true"></span></a>')


def tele_btn(label="Hỗ trợ khách hàng qua Telegram", cls=""):
    return (f'<a class="button lx-tele {cls}" href="{TELE}" target="_blank" rel="nofollow noopener" aria-label="{label}">'
            f'<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M9.8 15.6l-.4 4.2c.6 0 .9-.3 1.2-.6l2.9-2.7 6 4.4c1.1.6 1.9.3 2.2-1l3.9-18.4c.4-1.600-.6-2.200-1.700-1.800L1.300 8.500C-.2 9.100-.2 10 1 10.400l5.800 1.800L20.400 3.700c.6-.4 1.200-.2.700.2z"/></svg>'
            f'<span>{label}</span></a>')


def cta(**_):
    return ('<div class="promo-pair">' + promo("promo-88k", REG, sizes="(max-width: 849px) 94vw, 480px")
            + promo("promo-rut", LOGINS[0], sizes="(max-width: 849px) 94vw, 480px") + '</div>')


def cta_box(title, text):
    return f'<div class="promo-box"><p class="promo-lead"><strong>{title}</strong> {text}</p>{cta()}</div>'


POST_ITEMS = [
    ("register", "b-dang-ky", "Hướng dẫn đăng ký Lixi88 nhận +188K", "Các bước đăng ký tài khoản đơn giản, nhận hỗ trợ trực tiếp từ admin [...]"),
    ("deposit", "b-nap-dau", "Hướng dẫn nạp tiền Lixi88 tặng 15%", "Các bước nạp an toàn, nhanh chóng cùng ưu đãi tặng 15% tiền nạp [...]"),
    ("withdraw", "b-ca-cao-boi", "Hướng dẫn rút tiền Lixi88 nhanh gọn", "Quy trình rút tiền rõ ràng từng bước, hỗ trợ rút 100% [...]"),
    ("about", "b-hero-pc", "Giới thiệu Lixi88 – nhà cái xổ số 3 miền", "Tổng quan nhà cái, dịch vụ chính và thế mạnh xổ số 3 miền [...]"),
    ("contact", "b-xo-so", "Liên hệ Lixi88 – hỗ trợ trực tiếp từ admin", "Nhận hỗ trợ trực tiếp từ admin khi cần tra soát hoặc giải đáp [...]"),
]
POST_IMG = {k: img for k, img, *_ in POST_ITEMS}


def badge(small="is-xsmall"):
    return (f'<div class="badge absolute top post-date badge-outline"><div class="badge-inner">'
            f'<span class="post-date-day">{TODAY_D.day:02d}</span><br><span class="post-date-month {small}">Th{TODAY_D.month}</span></div></div>')


def post_cards(keys):
    out = []
    for key, img, title, desc in POST_ITEMS:
        if key not in keys:
            continue
        p = PAGES[key]["path"]
        out.append(
            f'<div class="col post-item"><div class="col-inner"><div class="box box-normal box-text-bottom box-blog-post has-hover">'
            f'<div class="box-image"><div class="image-cover" style="padding-top:50%;">'
            f'<a href="{p}" class="plain" aria-label="{esc(title)}">{pic(img, "(max-width: 849px) 92vw, 350px", ALT[img], "attachment-medium size-medium wp-post-image")}</a></div></div>'
            f'<div class="box-text text-center"><div class="box-text-inner blog-post-inner"><h5 class="post-title is-large">'
            f'<a href="{p}" class="plain">{title}</a></h5><div class="is-divider"></div><p class="from_the_blog_excerpt">{desc}</p></div></div>'
            f'{badge()}</div></div></div>'
        )
    return '<div class="row large-columns-3 medium-columns-1 small-columns-1">' + "".join(out) + '</div>'


def related(exclude):
    keys = [k for k in ("register", "deposit", "withdraw", "about", "contact") if k != exclude][:3]
    return post_cards(keys)


def faq_html(faqs):
    items = []
    for i, (q, a) in enumerate(faqs):
        aid = f"accordion-{i + 1}"
        items.append(
            f'<div id="{aid}" class="accordion-item"><a id="{aid}-label" class="accordion-title plain" href="#accordion-item-{i + 1}" '
            f'aria-expanded="false" aria-controls="{aid}-content"><button class="toggle" aria-label="Toggle"><i class="icon-angle-down"></i></button>'
            f'<span>{q}</span></a><div id="{aid}-content" class="accordion-inner" aria-labelledby="{aid}-label"><p>{a}</p></div></div>'
        )
    return '<div class="accordion">' + "".join(items) + '</div>'


def stitle(text, tag="h2"):
    return (f'<div class="container section-title-container"><{tag} class="section-title section-title-center"><b></b>'
            f'<span class="section-title-main">{text}</span><b></b></{tag}></div>')


# ---------------------------------------------------------------- layout
def layout(key, title, desc, body, schema_extra=None, crumbs=None, og_title=None, is_home=False, noindex=False):
    path = PAGES[key]["path"] if key in PAGES else "/404.html"
    canon = url(path)
    robots = "noindex, nofollow" if NOINDEX_ALL else "noindex, follow" if noindex else "index, follow, max-snippet:-1, max-video-preview:-1, max-image-preview:large"

    def nav_items(cls_li="", sidebar=False):
        out = []
        for k, p in PAGES.items():
            active = " active current-menu-item" if k == key else ""
            if sidebar:
                out.append(f'<li class="menu-item{active}"><a href="{p["path"]}"{" aria-current=\"page\"" if k == key else ""}>{p["nav"]}</a></li>')
            else:
                out.append(
                    f'<li class="menu-item menu-item-design-default{active}"><a href="{p["path"]}" class="nav-top-link"'
                    f'{" aria-current=\"page\"" if k == key else ""}>{p["nav"]}</a></li>'
                )
        return "".join(out)

    graph = [
        {"@type": "Organization", "@id": url("/#organization"), "name": BRAND, "url": url("/"),
         "logo": {"@type": "ImageObject", "url": url("/assets/icon-512.png"), "width": 512, "height": 512}},
        {"@type": "WebSite", "@id": url("/#website"), "url": url("/"), "name": BRAND, "inLanguage": "vi",
         "publisher": {"@id": url("/#organization")}},
        {"@type": "WebPage", "@id": canon + "#webpage", "url": canon, "name": title, "description": desc, "inLanguage": "vi",
         "isPartOf": {"@id": url("/#website")}, "about": {"@id": url("/#organization")},
         "primaryImageOfPage": {"@type": "ImageObject", "url": url("/assets/og-image.jpg"), "width": 1200, "height": 630},
         "datePublished": TODAY, "dateModified": TODAY, "breadcrumb": {"@id": canon + "#breadcrumb"}},
    ]
    crumb_items = [("Trang chủ", "/")] + (crumbs or [])
    graph.append({
        "@type": "BreadcrumbList", "@id": canon + "#breadcrumb",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": url(p)} for i, (n, p) in enumerate(crumb_items)
        ],
    })
    graph += schema_extra or []
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))

    preload = ""
    if is_home:
        preload = (
            f'<link rel="preload" as="image" imagesrcset="{srcset("hero-mb")}" imagesizes="100vw" type="image/webp" media="(max-width: 549px)" fetchpriority="high">\n'
            f'<link rel="preload" as="image" imagesrcset="{srcset("hero-pc")}" imagesizes="(max-width: 1100px) 100vw, 1080px" type="image/webp" media="(min-width: 550px)" fetchpriority="high">\n'
        )

    def _hb(i, href, label, extra=""):
        return (f'<li class="html header-button-{i}"><div class="header-button"><a rel="nofollow sponsored noopener" target="_blank" href="{href}" '
                f'class="button success is-large lx-hbtn{extra}" style="border-radius:15px;"><span>{label}</span></a></div></li>')
    hdr_btns = (_hb(1, REG, "Đăng Ký +188K", " lx-hbtn--reg")
                + "".join(_hb(i + 2, LOGINS[i], f"Đăng Nhập {i + 1}") for i in range(3)))
    foot_links = "".join(
        f'<div class="ux-menu-link flex menu-item"><a class="ux-menu-link__link flex" href="{p["path"]}"><span class="ux-menu-link__text">'
        f'{p["nav"] if k != "home" else "Trang chủ Lixi88"}</span></a></div>' for k, p in PAGES.items()
    )
    logo_img = f'<img width="764" height="212" src="/assets/logo-lixi88.webp" class="header_logo header-logo" alt="{BRAND} - Chơi dễ, trúng nhanh">'

    return f"""<!DOCTYPE html>
<html lang="vi" class="loading-site no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{canon}">
<link rel="alternate" hreflang="vi" href="{canon}">
<link rel="alternate" hreflang="x-default" href="{canon}">
<meta name="theme-color" content="#440000">
<meta name="author" content="{BRAND}">
<meta property="og:locale" content="vi_VN">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:title" content="{esc(og_title or title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{url('/assets/og-image.jpg')}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{BRAND} - Đăng ký +188K, tặng 15% tiền nạp">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(og_title or title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{url('/assets/og-image.jpg')}">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png">
<link rel="icon" type="image/png" sizes="192x192" href="/assets/icon-192.png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
{preload}<link rel="preload" href="/assets/fonts/roboto-400.ttf" as="font" type="font/ttf" crossorigin>
<link rel="stylesheet" href="{TH}/css/flatsome.css">
<link rel="stylesheet" href="/assets/fonts.css">
<link rel="stylesheet" href="{TH}/css/custom.css">
<link rel="stylesheet" href="/assets/extra.css">
<script type="application/ld+json">{ld}</script>
</head>
<body class="{'home ' if is_home else ''}page wp-theme-flatsome full-width lightbox nav-dropdown-has-arrow nav-dropdown-has-shadow nav-dropdown-has-border">
<a class="skip-link screen-reader-text" href="#main">Bỏ qua, đến nội dung chính</a>
<div id="wrapper">
<header id="header" class="header has-sticky sticky-jump">
 <div class="header-wrapper">
  <div id="masthead" class="header-main">
   <div class="header-inner flex-row container logo-left medium-logo-center" role="navigation">
    <div id="logo" class="flex-col logo"><a href="/" title="{BRAND} - Trang chủ" rel="home">{logo_img}</a></div>
    <div class="flex-col show-for-medium flex-left"><ul class="mobile-nav nav nav-left"><li class="nav-icon has-icon"><a href="#" data-open="#main-menu" data-pos="left" data-bg="main-menu-overlay" data-color="" class="is-small" aria-label="Menu" aria-controls="main-menu" aria-expanded="false"><i class="icon-menu"></i></a></li></ul></div>
    <div class="flex-col hide-for-medium flex-left flex-grow"><ul class="header-nav header-nav-main nav nav-left nav-uppercase"></ul></div>
    <div class="flex-col hide-for-medium flex-right"><ul class="header-nav header-nav-main nav nav-right nav-uppercase">{hdr_btns}</ul></div>
    <div class="flex-col show-for-medium flex-right"><ul class="mobile-nav nav nav-right"></ul></div>
   </div>
   <div class="container"><div class="top-divider full-width"></div></div>
  </div>
  <div id="wide-nav" class="header-bottom wide-nav nav-dark flex-has-center">
   <div class="flex-row container">
    <div class="flex-col hide-for-medium flex-center"><ul class="nav header-nav header-bottom-nav nav-center nav-divided nav-size-large nav-spacing-medium nav-uppercase">{nav_items()}</ul></div>
    <div class="flex-col show-for-medium flex-grow"><ul class="nav header-bottom-nav nav-center mobile-nav nav-divided nav-size-large nav-spacing-medium nav-uppercase">{hdr_btns}</ul></div>
   </div>
  </div>
  <div class="header-bg-container fill"><div class="header-bg-image fill"></div><div class="header-bg-color fill"></div></div>
 </div>
</header>
<main id="main" class="">
{body}
</main>
<footer id="footer" class="footer-wrapper">
 <section class="section dark" id="section_footer">
  <div class="bg section-bg fill bg-fill bg-loaded"></div>
  <div class="section-content relative">
   <div class="row">
    <div class="col medium-4 small-12 large-4"><div class="col-inner text-center"><div class="ux-logo has-hover align-middle ux_logo inline-block" style="max-width:100%!important;width:397.5px!important"><a class="ux-logo-link block image-zoom" href="/" title="{BRAND}" style="padding:15px;"><img src="/assets/logo-lixi88.webp" width="764" height="212" alt="{BRAND}" class="ux-logo-image block" style="height:100px;width:auto;margin:0 auto;" loading="lazy"></a></div></div></div>
    <div class="col medium-6 small-12 large-6"><div class="col-inner"><p><a href="/"><strong>{BRAND}</strong></a> là nhà cái cá cược trực tuyến mạnh về xổ số Bắc – Trung – Nam, bên cạnh tài xỉu, thể thao, casino live, bắn cá và đá gà. Giao diện đơn giản, khuyến mãi lớn, nạp rút nhanh. Website này giới thiệu thông tin và các link truy cập {BRAND}.</p></div></div>
   </div>
   <div class="row">
    <div class="col medium-4 small-12 large-4"><div class="col-inner">
     <div class="ux-menu stack stack-col justify-start ux-menu--divider-solid"><div class="ux-menu-title flex">VỀ CHÚNG TÔI</div>{foot_links}</div>
     <div class="lx-gamble"><span class="lx-18">18+</span><span>GAMBLE<br>RESPONSIBLY</span></div>
    </div></div>
    <div class="col medium-4 small-12 large-4"><div class="col-inner"><div class="text">
     <h3><strong>TIN TỨC NHÀ CÁI</strong></h3>
     <ul>
      <li><strong><a href="{PAGES['register']['path']}">Đăng ký +188K</a></strong></li>
      <li><strong><a href="{PAGES['deposit']['path']}">Nạp tiền tặng 15%</a></strong></li>
      <li><strong><a href="{PAGES['withdraw']['path']}">Hướng dẫn rút tiền</a></strong></li>
      <li><strong><a href="{PAGES['about']['path']}">Giới thiệu {BRAND}</a></strong></li>
     </ul></div></div></div>
    <div class="col medium-4 small-12 large-4"><div class="col-inner"><div class="text">
     <h3><strong>ƯU ĐÃI HOT</strong></h3>
     {promo("promo-88k", REG, sizes="(max-width: 849px) 94vw, 360px")}
     <h3 style="margin-top:14px"><strong>HỖ TRỢ KHÁCH HÀNG</strong></h3>
     <p>{tele_btn("Chat Telegram với admin")}</p>
    </div></div></div>
   </div>
  </div>
 </section>
 <div class="absolute-footer dark medium-text-center text-center"><div class="container clearfix"><div class="footer-primary pull-left"><div class="copyright-footer">
  Copyright {YEAR} © <strong>{BRAND} Trang Chủ Chính Thức</strong><br><span class="responsible-gaming"><strong>18+</strong> Nội dung chỉ dành cho người từ 18 tuổi trở lên. Chơi có trách nhiệm – hãy đặt giới hạn thời gian và ngân sách, dừng lại khi không còn là giải trí.</span>
 </div></div></div></div>
 <a href="#top" class="back-to-top button icon invert plain fixed bottom z-1 is-outline hide-for-medium circle" id="top-link" aria-label="Lên đầu trang"><i class="icon-angle-up"></i></a>
</footer>
</div>
<div id="main-menu" class="mobile-sidebar no-scrollbar mfp-hide">
 <div class="sidebar-menu no-scrollbar">
  <ul class="nav nav-sidebar nav-vertical nav-uppercase" data-tab="1">{nav_items(sidebar=True)}</ul>
 </div>
</div>
<a class="lx-tele-fab" href="{TELE}" target="_blank" rel="nofollow noopener" aria-label="Hỗ trợ khách hàng qua Telegram" title="Hỗ trợ khách hàng – Telegram">
 <svg viewBox="0 0 24 24" width="28" height="28" aria-hidden="true"><path fill="currentColor" d="M9.8 15.6l-.4 4.2c.6 0 .9-.3 1.2-.6l2.9-2.7 6 4.4c1.1.6 1.9.3 2.2-1l3.9-18.4c.4-1.600-.6-2.200-1.700-1.800L1.300 8.500C-.2 9.100-.2 10 1 10.400l5.800 1.800L20.400 3.700c.6-.4 1.200-.2.700.2z"/></svg><span>Hỗ trợ</span></a>
<aside id="lx-bottom" class="lx-bottom" role="complementary" aria-label="Ưu đãi và link vào Lixi88">
 <div class="lx-bottom__list">
  {promo("promo-88k", LOGINS[0], cls="lx-bar", sizes="(max-width: 849px) 80vw, 360px", lazy=False)}
  {promo("promo-100k", LOGINS[1], cls="lx-bar", sizes="(max-width: 849px) 80vw, 360px", lazy=False)}
  {promo("promo-rut", LOGINS[2], cls="lx-bar", sizes="(max-width: 849px) 80vw, 360px", lazy=False)}
 </div>
 <button type="button" class="lx-bottom__close" aria-label="Đóng banner">&times;</button>
</aside>
<script src="{TH}/js/jquery.min.js"></script>
<script src="{TH}/js/jquery-migrate.min.js"></script>
<script src="{TH}/js/hoverIntent.min.js"></script>
<script>var flatsomeVars={{"theme":{{"version":"3.17.1"}},"ajaxurl":"","rtl":"","sticky_height":"70","stickyHeaderHeight":"0","scrollPaddingTop":"0","assets_url":"{TH}/","lightbox":{{"close_markup":"<button title=\\"%title%\\" type=\\"button\\" class=\\"mfp-close\\"><svg xmlns=\\"http://www.w3.org/2000/svg\\" width=\\"28\\" height=\\"28\\" viewBox=\\"0 0 24 24\\" fill=\\"none\\" stroke=\\"currentColor\\" stroke-width=\\"2\\" stroke-linecap=\\"round\\" stroke-linejoin=\\"round\\"><line x1=\\"18\\" y1=\\"6\\" x2=\\"6\\" y2=\\"18\\"></line><line x1=\\"6\\" y1=\\"6\\" x2=\\"18\\" y2=\\"18\\"></line></svg></button>","close_btn_inside":false}},"user":{{"can_edit_pages":false}},"i18n":{{"mainMenu":"Menu","toggleButton":"Toggle"}},"options":{{}}}};</script>
<script src="{TH}/js/flatsome.js"></script>
<script>(function(){{var b=document.getElementById("lx-bottom"),x=b&&b.querySelector(".lx-bottom__close");if(x)x.addEventListener("click",function(){{b.classList.add("is-hidden");document.body.classList.add("lx-nobar")}})}})();</script>
</body>
</html>
"""


def write(rel, content):
    full = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf8") as f:
        f.write(content)


def inner(key, h1, lead, content, crumb_name, extra=None):
    body = f"""<div id="content" class="blog-wrapper blog-single page-wrapper">
 <div class="row align-center"><div class="large-10 col">
  <article class="post type-post status-publish format-standard has-post-thumbnail hentry"><div class="article-inner">
   <header class="entry-header">
    <div class="entry-header-text entry-header-text-top text-center"><h1 class="entry-title">{h1}</h1><div class="entry-divider is-divider small"></div></div>
    <div class="entry-image relative"><a class="promo-card entry-link" href="{REG}" {EXT} aria-label="Đăng ký Lixi88 nhận ưu đãi">{pic(POST_IMG[key], "(max-width: 849px) 100vw, 880px", h1, "attachment-large size-large wp-post-image", prio=True)}<span class="shine" aria-hidden="true"></span></a>{badge("is-small")}</div>
   </header>
   <div class="entry-content single-page">
    <nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/">Trang chủ</a></li><li><span aria-current="page">{crumb_name}</span></li></ol></nav>
    <p class="lead">{lead}</p>
    {content}
   </div>
  </div></article>
 </div></div>
 <div class="row"><div class="col small-12 large-12"><div class="col-inner">
  {stitle("Xem thêm về Lixi88")}
  {related(key)}
 </div></div></div>
</div>"""
    return tok(body)


# ================================================================= HOME
HOME_FAQ = [
    ("Lixi88 là gì?",
     "Lixi88 là nhà cái cá cược trực tuyến tập trung mạnh vào xổ số 3 miền Bắc – Trung – Nam, bên cạnh tài xỉu, thể thao, casino live, game bài, bắn cá và đá gà. Nhà cái có giao diện đơn giản, khuyến mãi lớn và nạp rút nhanh."),
    ("Lixi88 có những trò chơi nào nổi bật?",
     "Thế mạnh lớn nhất là xổ số: xổ số truyền thống 3 miền, xổ số siêu tốc, xổ số livestream và xổ số VIP. Ngoài ra còn có mini game Tài Xỉu, games dân gian, cược thể thao, Casino Live, game bài (Poker...), bắn cá và đá gà."),
    ("Làm thế nào để đăng ký tài khoản Lixi88 nhận +188K?",
     'Bấm nút <strong>Đăng ký +188K</strong> trên trang này để mở link đăng ký chính thức, điền tên đăng nhập, mật khẩu và thông tin cần thiết rồi xác nhận. Đăng ký qua link này để được admin hỗ trợ trực tiếp. Xem chi tiết tại <a href="[[P_REG]]">hướng dẫn đăng ký Lixi88</a>.'),
    ("Link đăng nhập Lixi88 nào là chính thức?",
     "Trang này cập nhật các banner ưu đãi và ô trò chơi dẫn tới link đăng nhập Lixi88 chính thức. Nếu một link bị chậm hoặc không vào được, bạn có thể thử banner hoặc ô game khác. Chỉ nên đăng nhập qua các link được cung cấp trên website này."),
    ("Nạp rút tại Lixi88 có nhanh không? Có tặng tiền nạp không?",
     'Lixi88 hướng đến nạp rút nhanh và hỗ trợ rút 100%. Nhà cái đang có ưu đãi tặng 15% tiền nạp. Xem các bước cụ thể tại <a href="[[P_DEP]]">hướng dẫn nạp tiền</a> và <a href="[[P_WD]]">hướng dẫn rút tiền</a>.'),
    ("Thông tin cá nhân tại Lixi88 có được bảo mật không?",
     "Lixi88 sử dụng mã hóa thông tin người dùng gửi về máy chủ, vì vậy thông tin của người sử dụng được bảo mật. Bạn vẫn nên đặt mật khẩu riêng và không chia sẻ mật khẩu hay mã OTP cho bất kỳ ai."),
]

HOME_ARTICLE = tok("""
<div class="intro-box"><p><a href="[[P_HOME]]"><strong>Lixi88</strong></a> là nhà cái cá cược trực tuyến hàng đầu Việt Nam, nổi bật với kho xổ số Bắc – Trung – Nam, mini game tài xỉu, cược thể thao, casino live, game bài, bắn cá và đá gà. Nhà cái có giao diện đơn giản, khuyến mãi lớn <mark>tặng 15% tiền nạp</mark>, nạp rút nhanh và cam kết bảo mật thông tin khách hàng. Đăng ký tài khoản qua banner chính thức để nhận <strong>+188K</strong> và được admin hỗ trợ trực tiếp.</p></div>
{STATS}
{G_UUDAI}

<h2 id="lixi88-la-gi">Lixi88 Là Gì? Tổng Quan Nhà Cái Lixi88</h2>
<p><strong>Lixi88</strong> là thương hiệu giải trí và cá cược trực tuyến với khẩu hiệu <mark>“Chơi dễ – Trúng nhanh”</mark>. Theo thông tin nhà cái công bố, đơn vị đặt tại Philippines và được cấp phép bởi PAGCOR – Philippines Amusement and Gaming Corporation, tổ chức do chính phủ Philippines quản lý.</p>
<p>Về định vị, Lixi88 tập trung mạnh vào xổ số đa dạng, bên cạnh tài xỉu, thể thao, casino và game slot. Thông tin người dùng gửi về máy chủ được mã hóa, giúp dữ liệu của thành viên được bảo mật.</p>

<h3>Hồ Sơ Lixi88 – Thông Tin Nhanh</h3>
<table>
<tbody>
<tr><th>Tên thương hiệu</th><td>Lixi88</td></tr>
<tr><th>Khẩu hiệu</th><td>Chơi dễ – Trúng nhanh</td></tr>
<tr><th>Lĩnh vực</th><td>Cá cược và giải trí trực tuyến</td></tr>
<tr><th>Thế mạnh</th><td>Xổ số Bắc – Trung – Nam</td></tr>
<tr><th>Dịch vụ chính</th><td>Xổ số, Tài Xỉu, Thể thao, Casino Live, Game bài, Bắn cá, Đá gà</td></tr>
<tr><th>Giấy phép</th><td>PAGCOR (Philippines) theo thông tin nhà cái công bố</td></tr>
<tr><th>Khuyến mãi</th><td>Tặng 15% tiền nạp</td></tr>
<tr><th>Bảo mật</th><td>Mã hóa thông tin người dùng</td></tr>
<tr><th>Rút tiền</th><td>Hỗ trợ rút 100%</td></tr>
</tbody>
</table>
{G_88K}
<p>Để tìm hiểu kỹ hơn về thương hiệu, bạn có thể xem trang <a href="[[P_ABOUT]]">Giới thiệu Lixi88</a>.</p>

<h3>Nhận Biết Link Lixi88 Chính Thức</h3>
<p>Tên miền nhà cái có thể thay đổi theo thời gian, vì vậy bạn nên truy cập Lixi88 thông qua các banner và ô game được cập nhật trên website này – tất cả đều dẫn tới <a href="[[REG]]" [[EXT]]>link chính thức</a>. Nếu link này chậm, hãy bấm sang banner hoặc ô game khác.</p>
<div class="note warn">Không nhập mật khẩu hoặc mã OTP trên những đường dẫn không rõ nguồn gốc. Admin Lixi88 sẽ không bao giờ hỏi mật khẩu hay mã OTP của bạn.</div>

<h2 id="dich-vu">Lixi88 Có Những Dịch Vụ Nào?</h2>
<p>Hệ sinh thái <mark>Lixi88</mark> được chia thành các nhóm sản phẩm rõ ràng để thành viên dễ chọn trò chơi phù hợp. Mỗi trò có luật chơi, tỷ lệ và thời gian nhận cược riêng, bạn nên đọc kỹ thể lệ trước khi tham gia.</p>

{GAMEGRID}
<h3>Xổ Số Lixi88 – Thế Mạnh Lớn Nhất</h3>
<p><strong>Xổ số</strong> là sản phẩm làm nên thương hiệu Lixi88, với nhiều hình thức để lựa chọn:</p>
<ul>
<li><strong>Xổ số truyền thống 3 miền:</strong> xổ số miền Bắc, miền Trung và miền Nam theo lịch quay của từng đài.</li>
<li><strong>Xổ số siêu tốc:</strong> kỳ quay nhanh, thích hợp cho người thích nhịp chơi dồn dập.</li>
<li><strong>Xổ số livestream:</strong> theo dõi quá trình quay thưởng trực tiếp.</li>
<li><strong>Xổ số VIP:</strong> dành cho thành viên muốn trải nghiệm các phòng chơi cao cấp hơn.</li>
</ul>
<p>Kết quả hợp lệ cần được đối chiếu đúng kỳ quay. Hãy kiểm tra thể lệ, tỷ lệ thanh toán và thời điểm đóng nhận cược trước khi xác nhận.</p>

<h3>Mini Game Tài Xỉu</h3>
<p><strong>Tài Xỉu</strong> là mini game có cách chơi đơn giản, mỗi ván diễn ra nhanh. Người chơi dự đoán kết quả theo luật hiển thị trong phòng chơi, đồng thời nên đặt giới hạn ngân sách cho mỗi lần tham gia.</p>

<h3>Games Dân Gian, Thể Thao, Casino Live Và Nhiều Trò Khác</h3>
<ul>
<li><strong>Games dân gian:</strong> các trò chơi quen thuộc, dễ làm quen.</li>
<li><strong>Cược thể thao:</strong> theo dõi nhiều giải đấu và thị trường cược khác nhau.</li>
<li><strong>Casino Live:</strong> bàn chơi trực tiếp với hình ảnh truyền hình từ bàn chơi.</li>
<li><strong>Game bài (Poker...):</strong> phòng chơi điện tử với luật riêng cho từng thể loại.</li>
<li><strong>Bắn cá:</strong> điều khiển súng, chọn mục tiêu và tính điểm theo hệ số của trò chơi.</li>
<li><strong>Đá gà:</strong> theo dõi và tham gia các trận đấu được phát sóng.</li>
</ul>

<h2 id="tai-khoan">Tạo Tài Khoản, Đăng Nhập Lixi88 Đơn Giản</h2>
<p>Để nhận được sự hỗ trợ trực tiếp từ admin, hãy đăng ký tài khoản chơi theo link chính thức. Quy trình chỉ gồm vài bước:</p>
<ol>
<li><strong>Bước 1:</strong> bấm vào banner <a href="[[REG]]" [[EXT]]><strong>Đăng ký +188K</strong></a> để mở trang đăng ký.</li>
<li><strong>Bước 2:</strong> điền tên đăng nhập và mật khẩu đủ mạnh.</li>
<li><strong>Bước 3:</strong> bổ sung họ tên, số điện thoại theo yêu cầu của biểu mẫu.</li>
<li><strong>Bước 4:</strong> xác minh thông tin và xác nhận đăng ký.</li>
<li><strong>Bước 5:</strong> bấm vào ô trò chơi hoặc banner trên trang để đăng nhập và vào chơi.</li>
</ol>
<p>Hướng dẫn đầy đủ, kèm cách xử lý khi quên mật khẩu, có tại trang <a href="[[P_REG]]">Hướng dẫn đăng ký Lixi88</a>.</p>

<h2 id="nap-rut">Nạp Rút Lixi88 – Nhanh Chóng, Rõ Ràng</h2>
<p>Lixi88 hướng đến trải nghiệm nạp rút nhanh. Mọi giao dịch đều được thực hiện trong khu vực quản lý tài khoản sau khi đăng nhập; thành viên cần đối chiếu số dư, hạn mức và thông tin người nhận trước khi xác nhận.</p>
<ul>
<li><a href="[[P_DEP]]">Hướng dẫn nạp tiền Lixi88</a>: các bước nạp, lưu ý khi chuyển khoản và cách lưu chứng từ.</li>
<li><a href="[[P_WD]]">Hướng dẫn rút tiền Lixi88</a>: kiểm tra số dư, tạo lệnh rút, nhập tài khoản nhận và theo dõi xử lý.</li>
</ul>
<p>Nếu giao dịch phát sinh sai lệch, hãy chuẩn bị mã giao dịch, thời điểm, số tiền và chứng từ rồi liên hệ admin qua trang <a href="[[P_CT]]">Liên hệ Lixi88</a>.</p>

{G_RUT}
<h2 id="khuyen-mai">Khuyến Mãi Lixi88 – Tặng 15% Tiền Nạp</h2>
<p>Lixi88 đang có ưu đãi <strong>tặng 15% tiền nạp</strong> cho thành viên. Ngoài ra, khi đăng ký qua nút <strong>Đăng ký +188K</strong> bạn sẽ được admin hỗ trợ trực tiếp trong quá trình tạo tài khoản. Điều kiện áp dụng, mức nạp tối thiểu và yêu cầu doanh thu (nếu có) cần được kiểm tra với admin trước khi tham gia.</p>

{G_100K}
<h2>Vì Sao Chọn Lixi88?</h2>
<ul>
<li><strong>Giao diện:</strong> đơn giản, dễ thao tác trên cả điện thoại lẫn máy tính.</li>
<li><strong>Khuyến mãi:</strong> lớn, tặng 15% tiền nạp.</li>
<li><strong>Nạp / rút:</strong> nhanh, hỗ trợ rút 100%.</li>
<li><strong>Bảo mật:</strong> mã hóa thông tin người dùng gửi về máy chủ.</li>
<li><strong>Hỗ trợ:</strong> admin hỗ trợ trực tiếp khi đăng ký qua link chính thức.</li>
</ul>

<h2>Chơi Có Trách Nhiệm</h2>
<div class="note warn"><strong>CẢNH BÁO 18+:</strong> cá cược chỉ dành cho người từ 18 tuổi trở lên và phải tuân thủ pháp luật hiện hành. Hãy coi đây là hình thức giải trí, đặt ngân sách cố định, giới hạn thời gian chơi, không vay mượn và không cố gỡ khi thua. Nếu có dấu hiệu mất kiểm soát, hãy dừng chơi và tìm sự hỗ trợ kịp thời.</div>
""")

HOME_STATS = (
    '<div class="stat-grid">'
    f'<a class="stat" {go(REG)}><b>+188K</b><span>Đăng ký nhận ngay</span></a>'
    f'<a class="stat" {go(LOGINS[0])}><b>15%</b><span>Tặng tiền nạp</span></a>'
    f'<a class="stat" {go(LOGINS[1])}><b>100%</b><span>Hỗ trợ rút</span></a>'
    f'<a class="stat" {go(LOGINS[2])}><b>3 miền</b><span>Xổ số Bắc – Trung – Nam</span></a>'
    '</div>')
GAMEGRID = ('<div class="game-grid">' + "".join(
    f'<a {go(h)} aria-label="{a}"><img loading="lazy" decoding="async" width="480" height="480" src="/assets/img/tile-{n}-240.webp" '
    f'srcset="/assets/img/tile-{n}-240.webp 240w, /assets/img/tile-{n}-480.webp 480w" sizes="(max-width: 549px) 28vw, 150px" alt="{a}"><span class="shine" aria-hidden="true"></span></a>'
    for n, a, h in [("xo-so", "Xổ số 3 miền Lixi88", LOGINS[0]), ("tai-xiu", "Tài xỉu Lixi88", LOGINS[1]), ("xoc-dia", "Xóc đĩa Lixi88", LOGINS[2]),
                    ("bau-cua", "Bầu cua Lixi88", REG), ("ban-ca", "Bắn cá Lixi88", LOGINS[0]), ("mini-game", "Mini game Lixi88", LOGINS[1])]) + '</div>')
HOME_ARTICLE = (HOME_ARTICLE.replace("{STATS}", HOME_STATS).replace("{GAMEGRID}", GAMEGRID)
                .replace("{G_UUDAI}", promo("promo-uu-dai", REG, cls="promo-big", sizes="(max-width: 849px) 90vw, 560px"))
                .replace("{G_88K}", promo("promo-88k", REG, sizes="(max-width: 849px) 90vw, 560px"))
                .replace("{G_RUT}", promo("promo-rut", LOGINS[2], sizes="(max-width: 849px) 90vw, 560px"))
                .replace("{G_100K}", promo("promo-100k", LOGINS[1], sizes="(max-width: 849px) 90vw, 560px")))

HOME_TITLE = "LIXI88 | Đăng Ký +188K – Link Đăng Nhập Lixi88 Mới Nhất 2026"
HOME_DESC = "Lixi88 – nhà cái mạnh về xổ số 3 miền Bắc Trung Nam, tặng 15% tiền nạp, nạp rút nhanh. Đăng ký +188K và cập nhật link đăng nhập Lixi88 mới nhất."

def tile(img, alt, href, lazy=True):
    return (f'<div class="col medium-2 small-4 large-2"><div class="col-inner"><a class="tile-link" href="{href}" {EXT} aria-label="{alt}">'
            f'<img{' loading="lazy"' if lazy else ''} decoding="async" width="480" height="480" '
            f'src="/assets/img/tile-{img}-240.webp" srcset="/assets/img/tile-{img}-240.webp 240w, /assets/img/tile-{img}-480.webp 480w" '
            f'sizes="(max-width: 549px) 30vw, 170px" alt="{alt}"><span class="shine" aria-hidden="true"></span></a></div></div>')


home_body = tok(f"""<div id="content" role="main" class="content-area">
 <div class="hero-full"><div class="hero-bg" aria-hidden="true"></div><a class="hero-link" href="[[REG]]" [[EXT]] aria-label="Đăng ký Lixi88 nhận ưu đãi"><picture>
  <source media="(max-width: 549px)" type="image/webp" srcset="{srcset("hero-mb")}" sizes="100vw" width="1254" height="1254">
  <img fetchpriority="high" decoding="async" width="1783" height="882" src="/assets/img/hero-pc-1280.webp" srcset="{srcset("hero-pc")}" sizes="(max-width: 1200px) 100vw, 1180px" alt="Banner Lixi88 – nhà cái mạnh về xổ số Bắc Trung Nam, khuyến mãi lớn, tặng 15% tiền nạp, đăng ký +188K">
 </picture><span class="shine" aria-hidden="true"></span></a></div>
 <div class="gap-element clearfix" style="display:block; height:auto;"></div>
 <div class="row"><div class="col small-12 large-12"><div class="col-inner">
  <div class="home-promo">{promo("promo-100k", REG, lazy=False)}</div>
  <div class="row tile-row">
   {tile("xo-so", "Xổ số 3 miền Lixi88", LOGINS[0], False)}{tile("tai-xiu", "Tài xỉu Lixi88", LOGINS[1])}{tile("xoc-dia", "Xóc đĩa Lixi88", LOGINS[2])}{tile("bau-cua", "Bầu cua Lixi88", REG)}{tile("ban-ca", "Bắn cá Lixi88", LOGINS[0])}{tile("mini-game", "Mini game Lixi88", LOGINS[1])}
  </div>
  <div class="container section-title-container"><h1 class="section-title section-title-center"><b></b><span class="section-title-main">LIXI88 | Top nhà cái uy tín hàng đầu Việt Nam | Đăng ký +188K</span><b></b></h1></div>
 </div></div></div>
 <div class="row"><div class="col textabc small-12 large-12" tabindex="0" role="region" aria-label="Thông tin chi tiết về Lixi88"><div class="col-inner">{HOME_ARTICLE}</div></div></div>
 <section class="section" id="section_faq" style="padding-top:30px;padding-bottom:30px;">
  <div class="bg section-bg fill bg-fill bg-loaded"></div>
  <div class="section-content relative">
   {stitle("FAQ - Các câu hỏi thường gặp về Lixi88")}
   <div class="row"><div class="col small-12 large-12"><div class="col-inner">{faq_html(HOME_FAQ)}</div></div></div>
  </div>
 </section>
 <div class="row"><div class="col small-12 large-12"><div class="col-inner">
  {stitle("Bài viết mới nhất")}
  {post_cards(("register", "deposit", "withdraw"))}
 </div></div></div>
</div>""")

def plain(t):
    t = re.sub(r"<[^>]+>", "", html.unescape(tok(t)))
    return re.sub(r"\s+", " ", t).strip()


faq_ld = {
    "@type": "FAQPage", "@id": url("/#faq"), "inLanguage": "vi",
    "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in HOME_FAQ
    ],
}

write("index.html", layout("home", HOME_TITLE, HOME_DESC, home_body, schema_extra=[faq_ld], is_home=True))

# ================================================================= ABOUT
about_content = tok("""
<h2>Lixi88 Là Nhà Cái Như Thế Nào?</h2>
<p><strong>Lixi88</strong> là nhà cái cá cược trực tuyến hàng đầu Việt Nam, mạnh về xổ số Bắc – Trung – Nam. Nhà cái nằm tại Philippines và được cấp phép bởi PAGCOR – Philippines Amusement and Gaming Corporation, tổ chức do chính phủ Philippines quản lý (theo thông tin do nhà cái công bố).</p>
<table>
<tbody>
<tr><th>Tên thương hiệu</th><td>Lixi88 – Chơi dễ, trúng nhanh</td></tr>
<tr><th>Nguồn gốc &amp; pháp lý</th><td>Đặt tại Philippines, được cấp phép bởi PAGCOR</td></tr>
<tr><th>Định vị</th><td>Tập trung mạnh xổ số đa dạng, tài xỉu, thể thao, casino, game slot...</td></tr>
<tr><th>Bảo mật</th><td>Mã hóa thông tin người dùng gửi về máy chủ nên thông tin được bảo mật</td></tr>
<tr><th>Khuyến mãi</th><td>Tặng 15% tiền nạp</td></tr>
<tr><th>Rút tiền</th><td>Hỗ trợ rút 100%</td></tr>
</tbody>
</table>

<h2 id="dich-vu">Các Dịch Vụ Chính Của Lixi88</h2>
<h3>1. Xổ số – thế mạnh lớn nhất</h3>
<ul>
<li>Xổ số truyền thống 3 miền Bắc – Trung – Nam</li>
<li>Xổ số siêu tốc</li>
<li>Xổ số livestream</li>
<li>Xổ số VIP</li>
</ul>
<h3>2. Mini Games</h3>
<ul><li>Chơi Tài Xỉu</li></ul>
<h3>3. Games khác</h3>
<ul>
<li>Games dân gian</li>
<li>Cược thể thao</li>
<li>Casino Live, Game bài (Poker...), Bắn cá, Đá gà</li>
</ul>

<h2>Lixi88 Là Sự Lựa Chọn Đúng Đắn</h2>
<ul>
<li><strong>Giao diện:</strong> đơn giản, dễ sử dụng ngay từ lần đầu truy cập.</li>
<li><strong>Khuyến mãi:</strong> lớn – tặng 15% tiền nạp cho thành viên.</li>
<li><strong>Nạp / rút:</strong> nhanh chóng, hỗ trợ rút 100%.</li>
<li><strong>Bảo mật:</strong> thông tin khách hàng được bảo mật 100%.</li>
</ul>

<h2>Tạo Tài Khoản Đơn Giản</h2>
<p>Để nhận được sự hỗ trợ trực tiếp từ admin, hãy đăng ký tài khoản chơi theo link chính thức của Lixi88. Xem thêm <a href="[[P_REG]]">hướng dẫn đăng ký</a>, <a href="[[P_DEP]]">hướng dẫn nạp tiền</a> và <a href="[[P_WD]]">hướng dẫn rút tiền</a>.</p>
{CTA}
<div class="note warn"><strong>CẢNH BÁO 18+:</strong> cá cược chỉ dành cho người từ 18 tuổi trở lên. Hãy chơi có trách nhiệm và tuân thủ pháp luật hiện hành.</div>
""").replace("{CTA}", cta_box("Đăng ký Lixi88 ngay hôm nay", "Đăng ký qua link chính thức để nhận +188K và được admin hỗ trợ trực tiếp."))

write("gioi-thieu-lixi88/index.html", layout(
    "about", "Giới Thiệu Lixi88 – Nhà Cái Xổ Số 3 Miền Uy Tín Hàng Đầu",
    "Giới thiệu Lixi88: nhà cái mạnh về xổ số 3 miền Bắc Trung Nam, tài xỉu, thể thao, casino, bắn cá, đá gà. Khuyến mãi tặng 15% tiền nạp, nạp rút nhanh.",
    inner("about", "Giới Thiệu Lixi88 – Nhà Cái Cá Cược Trực Tuyến Hàng Đầu Việt Nam",
          "Tổng quan về Lixi88: pháp lý, dịch vụ chính, khuyến mãi và những lý do thành viên lựa chọn nhà cái.", about_content, "Giới thiệu Lixi88"),
    crumbs=[("Giới thiệu Lixi88", PAGES["about"]["path"])],
))


# ---- hình form đăng ký + chú thích đánh số (vị trí theo % của ảnh 821x563)
_PINS = [(1, 26.6, "Số điện thoại", "Nhập SĐT của bạn (đầu +84). Nhớ số này để lấy lại mật khẩu khi quên."),
         (2, 38.0, "Tên đăng nhập", "Đặt tên tài khoản dễ nhớ, chưa ai dùng."),
         (3, 49.4, "Mật khẩu đăng nhập", "Tạo mật khẩu đủ mạnh, dùng để vào chơi."),
         (4, 60.7, "Mật khẩu rút tiền", "Mật khẩu riêng dùng khi rút tiền – không nên trùng mật khẩu đăng nhập."),
         (5, 72.0, "Mã giới thiệu", "Đã điền sẵn 1111532 (mã của admin). Giữ nguyên để được hỗ trợ."),
         (6, 83.5, "Nút Đăng Ký", "Kiểm tra lại thông tin rồi bấm Đăng Ký để hoàn tất.")]
FORM_GUIDE = (
    '<div class="form-guide"><a class="form-guide__img promo-card" href="' + REG + '" ' + EXT + ' aria-label="Mở form đăng ký Lixi88">'
    '<img src="/assets/img/form-dang-ky-821.webp" srcset="/assets/img/form-dang-ky-480.webp 480w, /assets/img/form-dang-ky-821.webp 821w" '
    'sizes="(max-width: 849px) 94vw, 520px" width="821" height="563" alt="' + esc(ALT["form-dang-ky"]) + '" loading="lazy" decoding="async">'
    + "".join(f'<span class="pin pin--img{" pin--btn" if n == 6 else ""}" style="top:{y}%">{n}</span>' for n, y, *_ in _PINS)
    + '<span class="shine" aria-hidden="true"></span></a>'
    '<ol class="form-guide__list">'
    + "".join(f'<li><span class="pin{" pin--btn" if n == 6 else ""}">{n}</span><div><strong>{t}</strong><p>{d}</p></div></li>' for n, y, t, d in _PINS)
    + '</ol></div>'
    '<p class="form-guide__cta"><a class="button success is-large lx-hbtn lx-hbtn--reg" href="' + REG + '" ' + EXT + '><span>Đăng Ký +188K Ngay</span></a></p>'
)

# ================================================================= REGISTER
reg_content = tok("""
<h2>Link Đăng Ký Và Link Chơi Lixi88</h2>
<p>Hãy đăng ký tài khoản theo link chính thức bên dưới để được admin hỗ trợ trực tiếp. Sau khi đăng ký, bạn có thể vào chơi trên <strong>điện thoại</strong> hoặc <strong>máy tính</strong> qua một trong các link đăng nhập.</p>
{CTA0}

<h2>Xem Trước Form Đăng Ký Lixi88 (Có Chú Thích Từng Ô)</h2>
<p>Khi bấm vào nút <strong>Đăng ký +188K</strong>, cửa sổ đăng ký sẽ hiện ra như hình dưới. Chỉ cần điền lần lượt <strong>5 ô</strong> theo số thứ tự từ <span class="pin">1</span> đến <span class="pin">5</span> rồi bấm nút <span class="pin pin--btn">6</span> <strong>Đăng Ký</strong> là xong.</p>
{FORM_GUIDE}
<div class="note">💡 <strong>Mẹo nhỏ:</strong> ô <strong>Mã giới thiệu</strong> đã được điền sẵn là <strong>1111532</strong> (mã của admin). Bạn không cần sửa để được admin hỗ trợ trực tiếp.</div>
<div class="note warn">Chỉ đăng ký và đăng nhập qua các link trên website này. Không nhập mật khẩu hoặc mã OTP trên những đường dẫn không rõ nguồn gốc.</div>

<h2>Tóm Tắt Các Bước Đăng Ký Tài Khoản Lixi88</h2>
<ol class="steps">
<li><strong>Bước 1 – Mở form:</strong> bấm banner <a href="[[REG]]" [[EXT]]>Đăng ký +188K</a> để mở cửa sổ đăng ký chính thức.</li>
<li><strong>Bước 2 – Điền thông tin:</strong> nhập số điện thoại, tên đăng nhập, mật khẩu đăng nhập và mật khẩu rút tiền (xem hình có chú thích ở trên).</li>
<li><strong>Bước 3 – Kiểm tra mã giới thiệu:</strong> giữ nguyên mã <strong>1111532</strong> đã điền sẵn.</li>
<li><strong>Bước 4 – Hoàn tất:</strong> bấm nút <strong>Đăng Ký</strong>, sau đó đăng nhập và liên hệ admin nếu cần hỗ trợ.</li>
</ol>

<h2>Hướng Dẫn Đăng Nhập Lixi88</h2>
<ol class="steps">
<li><strong>Bước 1:</strong> bấm vào một trong các banner hoặc ô trò chơi trên website để mở link đăng nhập. Nếu link này chậm, hãy bấm banner khác.</li>
<li><strong>Bước 2:</strong> nhập tên tài khoản cùng mật khẩu đã đăng ký.</li>
<li><strong>Bước 3:</strong> hoàn thành bước xác minh bổ sung nếu được yêu cầu.</li>
<li><strong>Bước 4:</strong> xác nhận đăng nhập và kiểm tra thông tin tài khoản.</li>
</ol>

<h2>Quên Mật Khẩu Hoặc Tài Khoản Bị Khóa Thì Làm Sao?</h2>
<p>Khi không thể đăng nhập, hãy dùng chức năng quên mật khẩu trên trang đăng nhập hoặc <a href="[[P_CT]]">liên hệ admin</a> để được hỗ trợ. Nếu tài khoản bị khóa, hãy đọc kỹ thông báo thay vì liên tục thử đăng nhập. Tuyệt đối không chia sẻ mật khẩu hoặc mã OTP cho người khác.</p>

<h2>Sau Khi Đăng Ký</h2>
<p>Bạn có thể tìm hiểu tiếp <a href="[[P_DEP]]">cách nạp tiền</a> để nhận ưu đãi tặng 15% tiền nạp và <a href="[[P_WD]]">cách rút tiền</a> khi cần.</p>
""").replace("{CTA0}", cta(label="Link đăng nhập Lixi88")).replace("{FORM_GUIDE}", FORM_GUIDE)

write("dang-ky-lixi88/index.html", layout(
    "register", "Hướng Dẫn Đăng Ký Lixi88 Nhận +188K Nhanh Chóng, Đơn Giản",
    "Hướng dẫn đăng ký tài khoản Lixi88 từng bước, link đăng ký +188K và link đăng nhập trên điện thoại, máy tính. Được admin hỗ trợ trực tiếp.",
    inner("register", "Hướng Dẫn Đăng Ký Lixi88 Nhận +188K Nhanh Chóng",
          "Tạo tài khoản Lixi88 chỉ với vài bước đơn giản và nhận hỗ trợ trực tiếp từ admin.", reg_content, "Hướng dẫn đăng ký"),
    crumbs=[("Hướng dẫn đăng ký", PAGES["register"]["path"])],
))

# ================================================================= DEPOSIT
dep_content = tok("""
<div class="note">🎁 <strong>Khuyến mãi lớn:</strong> Lixi88 tặng 15% tiền nạp. Hãy hỏi admin về điều kiện áp dụng trước khi nạp.</div>
<h2>Hướng Dẫn Nạp Tiền Lixi88 Trong 6 Bước</h2>
<ol class="steps">
<li><strong>Bước 1 – Đăng nhập và mở mục nạp tiền:</strong> vào Lixi88 qua một trong các link <a href="[[L1]]" [[EXT]]>đăng nhập</a>, truy cập khu vực giao dịch và chọn <em>Nạp tiền</em>.</li>
<li><strong>Bước 2 – Chọn phương thức:</strong> chọn phương thức nạp đang được hỗ trợ như chuyển khoản ngân hàng hoặc mã QR.</li>
<li><strong>Bước 3 – Nhập số tiền:</strong> điền số tiền muốn nạp theo hạn mức hiển thị trên hệ thống và kiểm tra phí nếu có.</li>
<li><strong>Bước 4 – Kiểm tra thông tin nhận:</strong> đối chiếu ngân hàng, số tài khoản và nội dung chuyển khoản của lệnh nạp hiện tại.</li>
<li><strong>Bước 5 – Thanh toán:</strong> chuyển tiền đúng nội dung, lưu lại ảnh chụp chứng từ hoặc mã giao dịch.</li>
<li><strong>Bước 6 – Kiểm tra số dư:</strong> xem lịch sử nạp tiền. Nếu chưa được cập nhật, hãy <a href="[[P_CT]]">liên hệ admin</a> kèm chứng từ.</li>
</ol>

<h2>Lưu Ý Quan Trọng Khi Nạp Tiền</h2>
<ul>
<li>Luôn kiểm tra thông tin tài khoản nhận ngay trên hệ thống ở mỗi lần nạp, vì thông tin có thể thay đổi theo từng lệnh.</li>
<li>Không tạo lệnh nạp mới khi chưa xác định trạng thái của lệnh trước.</li>
<li>Chuyển đúng nội dung chuyển khoản để hệ thống ghi nhận nhanh nhất.</li>
<li>Không cung cấp OTP, mật khẩu hoặc chuyển thêm tiền theo yêu cầu từ tài khoản liên hệ chưa xác thực.</li>
</ul>

<h2>Ưu Đãi Tặng 15% Tiền Nạp</h2>
<p>Khi nạp tiền, thành viên Lixi88 có thể nhận ưu đãi <strong>tặng 15% tiền nạp</strong>. Mức nạp tối thiểu, thời hạn nhận và yêu cầu doanh thu (nếu có) sẽ do admin thông báo, vì vậy hãy xác nhận trước khi nạp để không bỏ lỡ ưu đãi.</p>

<h2>Chưa Có Tài Khoản?</h2>
<p>Hãy xem <a href="[[P_REG]]">hướng dẫn đăng ký Lixi88</a> để tạo tài khoản trong vài phút, sau đó quay lại nạp tiền. Khi cần rút, xem <a href="[[P_WD]]">hướng dẫn rút tiền</a>.</p>
{CTA}
""").replace("{CTA}", cta_box("Đăng ký để nhận ưu đãi nạp tiền", "Đăng ký qua link chính thức để được admin hỗ trợ trực tiếp và nhận ưu đãi tặng 15% tiền nạp."))

write("nap-tien-lixi88/index.html", layout(
    "deposit", "Hướng Dẫn Nạp Tiền Lixi88 – Tặng 15% Tiền Nạp, Nạp Nhanh",
    "Hướng dẫn nạp tiền Lixi88 từng bước, những lưu ý khi chuyển khoản và ưu đãi tặng 15% tiền nạp dành cho thành viên.",
    inner("deposit", "Hướng Dẫn Nạp Tiền Lixi88 – Tặng 15% Tiền Nạp",
          "Các bước nạp tiền Lixi88 an toàn, nhanh chóng và cách nhận ưu đãi tặng 15% tiền nạp.", dep_content, "Hướng dẫn nạp tiền"),
    crumbs=[("Hướng dẫn nạp tiền", PAGES["deposit"]["path"])],
))

# ================================================================= WITHDRAW
wd_content = tok("""
<div class="note">💸 Lixi88 <strong>hỗ trợ rút 100%</strong>. Hãy kiểm tra kỹ thông tin tài khoản nhận trước khi xác nhận lệnh rút.</div>
<h2>Hướng Dẫn Rút Tiền Lixi88 Trong 6 Bước</h2>
<ol class="steps">
<li><strong>Bước 1 – Kiểm tra số dư:</strong> đăng nhập và xác định khoản tiền đủ điều kiện rút.</li>
<li><strong>Bước 2 – Chuyển quỹ:</strong> nếu tiền đang nằm trong ví trò chơi, dùng chức năng <em>Chuyển quỹ</em> để đưa số dư về ví chính.</li>
<li><strong>Bước 3 – Tạo lệnh rút:</strong> mở mục <em>Rút tiền</em>, chọn phương thức nhận và kiểm tra hạn mức.</li>
<li><strong>Bước 4 – Nhập tài khoản nhận:</strong> điền ngân hàng, số tài khoản và tên chủ tài khoản khớp với thông tin đã đăng ký.</li>
<li><strong>Bước 5 – Xác nhận:</strong> nhập số tiền muốn rút, kiểm tra lại dữ liệu và hoàn thành bước bảo mật nếu được yêu cầu.</li>
<li><strong>Bước 6 – Theo dõi xử lý:</strong> xem lịch sử rút tiền để biết trạng thái giao dịch và số tiền thực nhận.</li>
</ol>

<h2>Lưu Ý Khi Rút Tiền Lixi88</h2>
<ul>
<li>Tên chủ tài khoản nhận tiền cần trùng với thông tin đã đăng ký để việc rút diễn ra suôn sẻ.</li>
<li>Kiểm tra kỹ số tài khoản ngân hàng trước khi xác nhận, vì lệnh sai thông tin có thể phải xử lý lại.</li>
<li>Khoản tiền thưởng khuyến mãi có thể có điều kiện riêng; hãy hỏi admin trước khi rút.</li>
<li>Không chia sẻ mật khẩu hoặc mã xác minh cho bất kỳ ai.</li>
</ul>

<h2>Tra Soát Khi Lệnh Rút Chưa Hoàn Tất</h2>
<p>Nếu lệnh rút phát sinh sai lệch, hãy chuẩn bị mã giao dịch, thời điểm thực hiện, số tiền và ảnh chụp màn hình liên quan, sau đó <a href="[[P_CT]]">liên hệ admin Lixi88</a> để được kiểm tra. Không nên tạo lệnh thay thế khi chưa xác định trạng thái của lệnh cũ.</p>

<h2>Câu Hỏi Thường Gặp Về Rút Tiền</h2>
<h3>Nhập sai thông tin ngân hàng có sửa được không?</h3>
<p>Khả năng chỉnh sửa phụ thuộc vào trạng thái giao dịch. Nếu lệnh chưa được xử lý, hãy kiểm tra chức năng hủy hoặc liên hệ admin trước khi tạo yêu cầu mới.</p>
<h3>Vì sao số dư ví chính khác với số tiền trong sảnh chơi?</h3>
<p>Một số nền tảng quản lý ví riêng cho từng sảnh. Tiền trong ví trò chơi có thể chưa xuất hiện ở ví chính cho đến khi chuyển quỹ.</p>
<p>Xem thêm <a href="[[P_DEP]]">hướng dẫn nạp tiền</a> hoặc <a href="[[P_REG]]">hướng dẫn đăng ký</a> nếu bạn mới tham gia.</p>
{CTA}
""").replace("{CTA}", cta_box("Cần hỗ trợ rút tiền?", "Đăng ký qua link chính thức để được admin hỗ trợ trực tiếp."))

write("rut-tien-lixi88/index.html", layout(
    "withdraw", "Hướng Dẫn Rút Tiền Lixi88 – Nhanh Chóng, Hỗ Trợ Rút 100%",
    "Hướng dẫn rút tiền Lixi88 từng bước, lưu ý khi nhập tài khoản nhận và cách tra soát khi lệnh rút chưa hoàn tất. Hỗ trợ rút 100%.",
    inner("withdraw", "Hướng Dẫn Rút Tiền Lixi88 – Nhanh Chóng, Hỗ Trợ Rút 100%",
          "Quy trình rút tiền Lixi88 rõ ràng, từ kiểm tra số dư đến theo dõi trạng thái giao dịch.", wd_content, "Hướng dẫn rút tiền"),
    crumbs=[("Hướng dẫn rút tiền", PAGES["withdraw"]["path"])],
))

# ================================================================= CONTACT
ct_content = tok("""
<h2>Nhận Hỗ Trợ Trực Tiếp Từ Admin</h2>
<p>Để nhận được <strong>sự hỗ trợ trực tiếp từ admin</strong>, hãy đăng ký tài khoản chơi theo link chính thức của Lixi88. Admin sẽ hỗ trợ bạn về đăng ký, đăng nhập, nạp tiền, rút tiền và khuyến mãi.</p>
{CTA0}

<h2>Kênh Hỗ Trợ Khách Hàng Qua Telegram</h2>
<p>Cần hỗ trợ nhanh? Tham gia nhóm Telegram chính thức để được admin giải đáp về đăng ký, đăng nhập, nạp – rút và khuyến mãi.</p>
<p class="lx-tele-wrap">{TELE_BTN}</p>

<h2>Khi Nào Nên Liên Hệ Admin?</h2>
<ul>
<li>Không đăng nhập được hoặc quên mật khẩu.</li>
<li>Lệnh nạp / rút chưa được ghi nhận sau thời gian chờ.</li>
<li>Cần hỏi điều kiện nhận ưu đãi tặng 15% tiền nạp.</li>
<li>Gặp sự cố kỹ thuật khi chơi.</li>
</ul>

<h2>Chuẩn Bị Thông Tin Để Được Xử Lý Nhanh</h2>
<ol class="steps">
<li><strong>Xác định vấn đề:</strong> tài khoản, giao dịch hay kỹ thuật.</li>
<li><strong>Chuẩn bị dữ liệu:</strong> tên tài khoản đã đăng ký, mã giao dịch, thời điểm thực hiện và số tiền.</li>
<li><strong>Ảnh chụp chứng từ:</strong> ảnh chuyển khoản hoặc màn hình lỗi (nếu có).</li>
<li><strong>Theo dõi phản hồi:</strong> bổ sung thông tin khi được yêu cầu và lưu lại kết quả xử lý.</li>
</ol>
<div class="note warn">Tuyệt đối không cung cấp mật khẩu hoặc mã OTP cho bất kỳ ai, kể cả người tự nhận là nhân viên hỗ trợ.</div>

<h2>Tham Khảo Thêm</h2>
<p>Xem <a href="[[P_REG]]">hướng dẫn đăng ký</a>, <a href="[[P_DEP]]">hướng dẫn nạp tiền</a> và <a href="[[P_WD]]">hướng dẫn rút tiền</a> để tự xử lý nhanh những vấn đề thường gặp.</p>
""").replace("{CTA0}", cta(label="Link đăng nhập Lixi88")).replace("{TELE_BTN}", tele_btn("Chat Telegram – Hỗ trợ khách hàng"))

write("lien-he-lixi88/index.html", layout(
    "contact", "Liên Hệ Lixi88 – Hỗ Trợ Trực Tiếp Từ Admin",
    "Liên hệ Lixi88: đăng ký qua link chính thức để nhận hỗ trợ trực tiếp từ admin về đăng nhập, nạp tiền, rút tiền và khuyến mãi.",
    inner("contact", "Liên Hệ Lixi88 – Hỗ Trợ Trực Tiếp Từ Admin",
          "Cách nhận hỗ trợ từ admin Lixi88 khi cần đăng ký, nạp rút hoặc tra soát giao dịch.", ct_content, "Liên hệ Lixi88"),
    crumbs=[("Liên hệ Lixi88", PAGES["contact"]["path"])],
))

# ================================================================= 404
nf_body = tok(f"""<div class="wrap" style="text-align:center;padding:40px 0">
  <h1>Không tìm thấy trang</h1>
  <p>Trang bạn truy cập không tồn tại hoặc đã được chuyển đi. Hãy quay về trang chủ hoặc chọn một chuyên mục bên dưới.</p>
  <p><a class="btn" href="/">Về trang chủ Lixi88</a></p>
  {related("")}
</div>""")
write("404.html", layout("home", "Không tìm thấy trang | Lixi88", "Trang không tồn tại. Quay về trang chủ Lixi88.", nf_body, noindex=True).replace(
    f'<link rel="canonical" href="{url("/")}">', ""))

# ================================================================= sitemap / robots / headers
SM_IMG = {"home": ["hero-pc-1783", "hero-mb-1254"], "register": ["b-dang-ky-1774"], "deposit": ["b-nap-dau-1774"],
          "withdraw": ["b-ca-cao-boi-1774"], "about": ["b-hero-pc-1783"], "contact": ["b-xo-so-1774"]}


def sm_imgs(k):
    return "".join(f"    <image:image><image:loc>{url('/assets/img/' + n + '.webp')}</image:loc></image:image>\n" for n in SM_IMG.get(k, []))


urls = "".join(
    f"  <url>\n    <loc>{url(p['path'])}</loc>\n    <lastmod>{TODAY}</lastmod>\n    <changefreq>{'daily' if k == 'home' else 'weekly'}</changefreq>\n    <priority>{'1.0' if k == 'home' else '0.8'}</priority>\n{sm_imgs(k)}  </url>\n"
    for k, p in PAGES.items()
)
write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n{urls}</urlset>\n')
write("robots.txt", f"User-agent: *\nAllow: /\nDisallow: /404.html\n\nSitemap: {url('/sitemap.xml')}\n")
write("_headers", """/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN
/assets/*
  Cache-Control: public, max-age=31536000, immutable
""")
HOST = SITE.split("//", 1)[1].rstrip("/")
if HOST.startswith("www."):
    HOST = HOST[4:]
write(".htaccess", f"""# Apache/LiteSpeed (TenTen cPanel): ép HTTPS + bỏ www, nén, cache, 404
# LƯU Ý: chỉ bật khi đã cài SSL cho tên miền
<IfModule mod_rewrite.c>
  RewriteEngine On
  RewriteCond %{{HTTPS}} off [OR]
  RewriteCond %{{HTTP_HOST}} ^www\\.{HOST.replace(".", "\\.")}$ [NC]
  RewriteRule ^(.*)$ https://{HOST}/$1 [L,R=301]
</IfModule>
ErrorDocument 404 /404.html
Options -Indexes
DirectoryIndex index.html
<IfModule mod_deflate.c>
  AddOutputFilterByType DEFLATE text/html text/css application/javascript application/json image/svg+xml
</IfModule>
<IfModule mod_expires.c>
  ExpiresActive On
  ExpiresByType image/webp "access plus 1 year"
  ExpiresByType image/png "access plus 1 year"
  ExpiresByType image/jpeg "access plus 1 year"
  ExpiresByType text/css "access plus 1 month"
  ExpiresByType application/javascript "access plus 1 month"
</IfModule>
""")

print(f"Đã build xong cho {SITE}")
if "example.com" in SITE:
    print("!! Nhớ chạy lại với tên miền thật:  python3 build.py https://ten-mien-cua-ban.com")
