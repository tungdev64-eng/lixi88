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

ROOT = os.path.dirname(os.path.abspath(__file__))

# =========================== CONFIG ===========================
SITE = (sys.argv[1] if len(sys.argv) > 1 else os.environ.get("SITE_URL", "https://lixiblog.com")).rstrip("/")
BRAND = "Lixi88"
REG = "https://lixi88lucky.com?linkId=1111532"
LOGINS = ["https://lxapp.xyz", "http://lixi88fpt.com", "http://lixi88asen.com"]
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


# ---------------------------------------------------------------- reusable blocks
def cta(label="Link vào Lixi88", reg_text="Đăng ký +88K", glow=True):
    return tok(f"""<div class="cta">
  <a class="btn btn-gold btn-xl{' glow' if glow else ''}" href="[[REG]]" [[EXT]]>{reg_text}</a>
  <p class="label">{label}</p>
  <div class="logins">
    <a class="btn" href="[[L1]]" [[EXT]]>Đăng nhập 1</a>
    <a class="btn" href="[[L2]]" [[EXT]]>Đăng nhập 2</a>
    <a class="btn" href="[[L3]]" [[EXT]]>Đăng nhập 3</a>
  </div>
</div>""")


def cta_box(title, text):
    return f'<div class="cta-box"><h2>{title}</h2><p>{text}</p>{cta(label="Hoặc chọn link đăng nhập")}</div>'


def related(exclude):
    items = [
        ("about", "🏆", "Giới thiệu Lixi88", "Tổng quan nhà cái, dịch vụ chính và thế mạnh xổ số 3 miền."),
        ("register", "📝", "Hướng dẫn đăng ký", "Đăng ký tài khoản đơn giản, nhận hỗ trợ trực tiếp từ admin."),
        ("deposit", "💰", "Hướng dẫn nạp tiền", "Các bước nạp an toàn và ưu đãi tặng 15% tiền nạp."),
        ("withdraw", "💸", "Hướng dẫn rút tiền", "Quy trình rút tiền nhanh gọn, rõ ràng từng bước."),
        ("contact", "🎧", "Liên hệ Lixi88", "Nhận hỗ trợ trực tiếp từ admin khi cần tra soát."),
    ]
    out = []
    for key, ico, title, desc in items:
        if key == exclude:
            continue
        out.append(
            f'<li><a class="card" href="{PAGES[key]["path"]}"><div class="thumb" aria-hidden="true">{ico}</div>'
            f'<div class="body"><h3>{title}</h3><p>{desc}</p></div></a></li>'
        )
    return '<ul class="cards">' + "".join(out[:3]) + "</ul>"


def faq_html(faqs):
    return '<div class="faq">' + "".join(
        f'<details><summary>{q}</summary><div class="ans"><p>{a}</p></div></details>' for q, a in faqs
    ) + "</div>"


def stitle(text):
    return f'<h2 class="stitle"><span>{text}</span></h2>'


# ---------------------------------------------------------------- layout
def layout(key, title, desc, body, schema_extra=None, crumbs=None, og_title=None, is_home=False, noindex=False):
    path = PAGES[key]["path"] if key in PAGES else "/404.html"
    canon = url(path)
    nav = "".join(
        f'<li><a href="{p["path"]}"{" aria-current=\"page\"" if k == key else ""}>{p["nav"]}</a></li>' for k, p in PAGES.items()
    )
    foot_nav = "".join(f'<li><a href="{p["path"]}">{p["nav"] if k != "home" else "Trang chủ Lixi88"}</a></li>' for k, p in PAGES.items())
    robots = "noindex, follow" if noindex else "index, follow, max-snippet:-1, max-video-preview:-1, max-image-preview:large"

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
    banner = ""
    if is_home:
        preload = (
            '<link rel="preload" as="image" href="/assets/banner-mb.webp" type="image/webp" media="(max-width: 549px)" fetchpriority="high">\n'
            '<link rel="preload" as="image" href="/assets/banner-pc.webp" type="image/webp" media="(min-width: 550px)" fetchpriority="high">\n'
        )
        banner = tok(f"""<a class="banner" href="[[REG]]" [[EXT]] aria-label="Đăng ký Lixi88 nhận +88K">
  <picture>
    <source media="(max-width: 549px)" srcset="/assets/banner-mb.webp" width="1024" height="768">
    <img src="/assets/banner-pc.webp" width="1920" height="550" alt="Banner Lixi88 - Đăng ký +88K, tặng 15% tiền nạp, xổ số 3 miền" fetchpriority="high" decoding="async">
  </picture>
</a>""")

    return f"""<!DOCTYPE html>
<html lang="vi">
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
<meta property="og:image:alt" content="{BRAND} - Đăng ký +88K, tặng 15% tiền nạp">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(og_title or title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{url('/assets/og-image.jpg')}">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png">
<link rel="icon" type="image/png" sizes="192x192" href="/assets/icon-192.png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
{preload}<link rel="preload" as="style" href="/assets/style.css">
<link rel="stylesheet" href="/assets/style.css">
<script type="application/ld+json">{ld}</script>
</head>
<body>
<a class="skip" href="#main">Bỏ qua, đến nội dung chính</a>
<header class="hdr">
  <div class="wrap hdr-main">
    <button class="burger" type="button" aria-label="Mở menu" aria-controls="menu" aria-expanded="false"><span></span><span></span><span></span></button>
    <a class="logo" href="/" title="{BRAND} - Trang chủ"><img src="/assets/logo.png" width="239" height="76" alt="{BRAND} - Chơi dễ, trúng nhanh"></a>
    <div class="hdr-btns">
      <a class="btn" href="{REG}" {EXT}>Đăng ký +88K</a>
      <a class="btn btn-login" href="{LOGINS[0]}" {EXT}>Đăng nhập</a>
    </div>
  </div>
  <nav class="nav" id="menu" aria-label="Menu chính">
    <div class="nav-head"><span>Menu {BRAND}</span><button class="nav-close" type="button" aria-label="Đóng menu">&times;</button></div>
    <ul>{nav}</ul>
  </nav>
</header>
<div class="overlay"></div>
<main id="main">
{banner}
{body}
</main>
<footer class="ftr">
  <div class="wrap">
    <div class="ftr-grid">
      <div>
        <a class="logo" href="/" title="{BRAND}"><img src="/assets/logo.png" width="239" height="76" alt="{BRAND}" loading="lazy"></a>
        <p><strong>{BRAND}</strong> – nhà cái cá cược trực tuyến mạnh về xổ số Bắc – Trung – Nam. Giao diện đơn giản, khuyến mãi lớn, nạp rút nhanh. Website này giới thiệu thông tin và các link truy cập {BRAND}.</p>
      </div>
      <div>
        <h2>Chuyên mục</h2>
        <ul>{foot_nav}</ul>
      </div>
      <div>
        <h2>Link vào {BRAND}</h2>
        <ul>
          <li><a href="{REG}" {EXT}>Đăng ký +88K</a></li>
          <li><a href="{LOGINS[0]}" {EXT}>Đăng nhập 1</a></li>
          <li><a href="{LOGINS[1]}" {EXT}>Đăng nhập 2</a></li>
          <li><a href="{LOGINS[2]}" {EXT}>Đăng nhập 3</a></li>
        </ul>
      </div>
    </div>
    <div class="warn18"><strong>⚠️ CẢNH BÁO 18+:</strong> Cá cược trực tuyến chỉ dành cho người từ 18 tuổi trở lên và phải tuân thủ pháp luật hiện hành. Hãy xem cá cược là hình thức giải trí, chủ động kiểm soát ngân sách và thời gian chơi, không vay mượn để cá cược và không cố gỡ khi thua. Chơi có trách nhiệm – Giải trí an toàn.</div>
    <p class="copy">© {YEAR} {BRAND}. Mọi quyền được bảo lưu.</p>
  </div>
</footer>
<div class="fixbar" role="complementary" aria-label="Đăng ký nhanh">
  <button class="fixbar-x" type="button" aria-label="Đóng thanh đăng ký">&times;</button>
  <a class="btn btn-gold" href="{REG}" {EXT}>Đăng ký +88K</a>
  <a class="btn" href="{LOGINS[0]}" {EXT}>Đăng nhập</a>
</div>
<script src="/assets/script.js" defer></script>
</body>
</html>
"""


def write(rel, content):
    full = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf8") as f:
        f.write(content)


def inner(key, h1, lead, content, crumb_name, extra=None):
    body = f"""<div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/">Trang chủ</a></li><li><span aria-current="page">{crumb_name}</span></li></ol></nav>
  <article class="post prose">
    <h1>{h1}</h1>
    <p class="lead">{lead}</p>
    {content}
  </article>
  {stitle("Xem thêm về Lixi88")}
  {related(key)}
</div>"""
    return tok(body)


# ================================================================= HOME
HOME_FAQ = [
    ("Lixi88 là gì?",
     "Lixi88 là nhà cái cá cược trực tuyến tập trung mạnh vào xổ số 3 miền Bắc – Trung – Nam, bên cạnh tài xỉu, thể thao, casino live, game bài, bắn cá và đá gà. Nhà cái có giao diện đơn giản, khuyến mãi lớn và nạp rút nhanh."),
    ("Lixi88 có những trò chơi nào nổi bật?",
     "Thế mạnh lớn nhất là xổ số: xổ số truyền thống 3 miền, xổ số siêu tốc, xổ số livestream và xổ số VIP. Ngoài ra còn có mini game Tài Xỉu, games dân gian, cược thể thao, Casino Live, game bài (Poker...), bắn cá và đá gà."),
    ("Làm thế nào để đăng ký tài khoản Lixi88 nhận +88K?",
     'Bấm nút <strong>Đăng ký +88K</strong> trên trang này để mở link đăng ký chính thức, điền tên đăng nhập, mật khẩu và thông tin cần thiết rồi xác nhận. Đăng ký qua link này để được admin hỗ trợ trực tiếp. Xem chi tiết tại <a href="[[P_REG]]">hướng dẫn đăng ký Lixi88</a>.'),
    ("Link đăng nhập Lixi88 nào là chính thức?",
     "Trang này cung cấp 3 link đăng nhập: Đăng nhập 1, Đăng nhập 2 và Đăng nhập 3. Nếu một link bị chậm hoặc không vào được, bạn có thể thử link còn lại. Chỉ nên đăng nhập qua các link được cung cấp trên website này."),
    ("Nạp rút tại Lixi88 có nhanh không? Có tặng tiền nạp không?",
     'Lixi88 hướng đến nạp rút nhanh và hỗ trợ rút 100%. Nhà cái đang có ưu đãi tặng 15% tiền nạp. Xem các bước cụ thể tại <a href="[[P_DEP]]">hướng dẫn nạp tiền</a> và <a href="[[P_WD]]">hướng dẫn rút tiền</a>.'),
    ("Thông tin cá nhân tại Lixi88 có được bảo mật không?",
     "Lixi88 sử dụng mã hóa thông tin người dùng gửi về máy chủ, vì vậy thông tin của người sử dụng được bảo mật. Bạn vẫn nên đặt mật khẩu riêng và không chia sẻ mật khẩu hay mã OTP cho bất kỳ ai."),
]

HOME_ARTICLE = tok("""
<p><a href="[[P_HOME]]"><strong>Lixi88</strong></a> là nhà cái cá cược trực tuyến hàng đầu Việt Nam, nổi bật với kho xổ số Bắc – Trung – Nam, mini game tài xỉu, cược thể thao, casino live, game bài, bắn cá và đá gà. Nhà cái có giao diện đơn giản, khuyến mãi lớn <strong>tặng 15% tiền nạp</strong>, nạp rút nhanh và cam kết bảo mật thông tin khách hàng. Đăng ký tài khoản qua link chính thức bên trên để nhận <strong>+88K</strong> và được admin hỗ trợ trực tiếp.</p>

<h2 id="lixi88-la-gi">Lixi88 Là Gì? Tổng Quan Nhà Cái Lixi88</h2>
<p><strong>Lixi88</strong> là thương hiệu giải trí và cá cược trực tuyến với khẩu hiệu “Chơi dễ – Trúng nhanh”. Theo thông tin nhà cái công bố, đơn vị đặt tại Philippines và được cấp phép bởi PAGCOR – Philippines Amusement and Gaming Corporation, tổ chức do chính phủ Philippines quản lý.</p>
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
<p>Để tìm hiểu kỹ hơn về thương hiệu, bạn có thể xem trang <a href="[[P_ABOUT]]">Giới thiệu Lixi88</a>.</p>

<h3>Nhận Biết Link Lixi88 Chính Thức</h3>
<p>Tên miền nhà cái có thể thay đổi theo thời gian, vì vậy bạn nên truy cập Lixi88 thông qua các link được cập nhật trên website này: một link <a href="[[REG]]" [[EXT]]>đăng ký</a> và ba link đăng nhập (<a href="[[L1]]" [[EXT]]>Đăng nhập 1</a>, <a href="[[L2]]" [[EXT]]>Đăng nhập 2</a>, <a href="[[L3]]" [[EXT]]>Đăng nhập 3</a>). Nếu link này chậm, hãy thử link khác.</p>
<div class="note warn">Không nhập mật khẩu hoặc mã OTP trên những đường dẫn không rõ nguồn gốc. Admin Lixi88 sẽ không bao giờ hỏi mật khẩu hay mã OTP của bạn.</div>

<h2 id="dich-vu">Lixi88 Có Những Dịch Vụ Nào?</h2>
<p>Hệ sinh thái Lixi88 được chia thành các nhóm sản phẩm rõ ràng để thành viên dễ chọn trò chơi phù hợp. Mỗi trò có luật chơi, tỷ lệ và thời gian nhận cược riêng, bạn nên đọc kỹ thể lệ trước khi tham gia.</p>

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
<li><strong>Bước 1:</strong> bấm nút <a href="[[REG]]" [[EXT]]><strong>Đăng ký +88K</strong></a> để mở trang đăng ký.</li>
<li><strong>Bước 2:</strong> điền tên đăng nhập và mật khẩu đủ mạnh.</li>
<li><strong>Bước 3:</strong> bổ sung họ tên, số điện thoại theo yêu cầu của biểu mẫu.</li>
<li><strong>Bước 4:</strong> xác minh thông tin và xác nhận đăng ký.</li>
<li><strong>Bước 5:</strong> chọn một trong các nút Đăng nhập để vào chơi.</li>
</ol>
<p>Hướng dẫn đầy đủ, kèm cách xử lý khi quên mật khẩu, có tại trang <a href="[[P_REG]]">Hướng dẫn đăng ký Lixi88</a>.</p>

<h2 id="nap-rut">Nạp Rút Lixi88 – Nhanh Chóng, Rõ Ràng</h2>
<p>Lixi88 hướng đến trải nghiệm nạp rút nhanh. Mọi giao dịch đều được thực hiện trong khu vực quản lý tài khoản sau khi đăng nhập; thành viên cần đối chiếu số dư, hạn mức và thông tin người nhận trước khi xác nhận.</p>
<ul>
<li><a href="[[P_DEP]]">Hướng dẫn nạp tiền Lixi88</a>: các bước nạp, lưu ý khi chuyển khoản và cách lưu chứng từ.</li>
<li><a href="[[P_WD]]">Hướng dẫn rút tiền Lixi88</a>: kiểm tra số dư, tạo lệnh rút, nhập tài khoản nhận và theo dõi xử lý.</li>
</ul>
<p>Nếu giao dịch phát sinh sai lệch, hãy chuẩn bị mã giao dịch, thời điểm, số tiền và chứng từ rồi liên hệ admin qua trang <a href="[[P_CT]]">Liên hệ Lixi88</a>.</p>

<h2 id="khuyen-mai">Khuyến Mãi Lixi88 – Tặng 15% Tiền Nạp</h2>
<p>Lixi88 đang có ưu đãi <strong>tặng 15% tiền nạp</strong> cho thành viên. Ngoài ra, khi đăng ký qua nút <strong>Đăng ký +88K</strong> bạn sẽ được admin hỗ trợ trực tiếp trong quá trình tạo tài khoản. Điều kiện áp dụng, mức nạp tối thiểu và yêu cầu doanh thu (nếu có) cần được kiểm tra với admin trước khi tham gia.</p>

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

HOME_TITLE = "LIXI88 | Đăng Ký +88K – Link Đăng Nhập Lixi88 Mới Nhất 2026"
HOME_DESC = "Lixi88 – nhà cái mạnh về xổ số 3 miền Bắc Trung Nam, tặng 15% tiền nạp, nạp rút nhanh. Đăng ký +88K và cập nhật link đăng nhập Lixi88 mới nhất."

home_body = f"""
<div class="wrap">
  {cta(label="Link đăng nhập Lixi88")}
  <ul class="tiles">
    <li><a class="tile" href="{PAGES['about']['path']}#dich-vu"><i aria-hidden="true">🎟️</i>Xổ số 3 miền</a></li>
    <li><a class="tile" href="{PAGES['about']['path']}#dich-vu"><i aria-hidden="true">🎲</i>Tài xỉu</a></li>
    <li><a class="tile" href="{PAGES['about']['path']}#dich-vu"><i aria-hidden="true">⚽</i>Thể thao</a></li>
    <li><a class="tile" href="{PAGES['about']['path']}#dich-vu"><i aria-hidden="true">🎰</i>Casino live</a></li>
    <li><a class="tile" href="{PAGES['about']['path']}#dich-vu"><i aria-hidden="true">🐟</i>Bắn cá</a></li>
    <li><a class="tile" href="{PAGES['about']['path']}#dich-vu"><i aria-hidden="true">🐓</i>Đá gà</a></li>
  </ul>
  <h1 class="stitle"><span>LIXI88 | Top nhà cái uy tín hàng đầu Việt Nam | Đăng ký +88K</span></h1>
  <div class="textabc" tabindex="0" role="region" aria-label="Thông tin chi tiết về Lixi88">{HOME_ARTICLE}</div>
  {stitle("FAQ - Các câu hỏi thường gặp về Lixi88")}
  {tok(faq_html(HOME_FAQ))}
  {stitle("Chuyên mục Lixi88")}
  <ul class="cards">
    <li><a class="card" href="{PAGES['about']['path']}"><div class="thumb" aria-hidden="true">🏆</div><div class="body"><h3>Giới thiệu Lixi88</h3><p>Tổng quan nhà cái, dịch vụ chính và thế mạnh xổ số 3 miền.</p></div></a></li>
    <li><a class="card" href="{PAGES['register']['path']}"><div class="thumb" aria-hidden="true">📝</div><div class="body"><h3>Hướng dẫn đăng ký</h3><p>Đăng ký tài khoản đơn giản, nhận hỗ trợ trực tiếp từ admin.</p></div></a></li>
    <li><a class="card" href="{PAGES['deposit']['path']}"><div class="thumb" aria-hidden="true">💰</div><div class="body"><h3>Hướng dẫn nạp tiền</h3><p>Các bước nạp an toàn và ưu đãi tặng 15% tiền nạp.</p></div></a></li>
    <li><a class="card" href="{PAGES['withdraw']['path']}"><div class="thumb" aria-hidden="true">💸</div><div class="body"><h3>Hướng dẫn rút tiền</h3><p>Quy trình rút tiền nhanh gọn, rõ ràng từng bước.</p></div></a></li>
    <li><a class="card" href="{PAGES['contact']['path']}"><div class="thumb" aria-hidden="true">🎧</div><div class="body"><h3>Liên hệ Lixi88</h3><p>Nhận hỗ trợ trực tiếp từ admin khi cần tra soát.</p></div></a></li>
  </ul>
</div>
"""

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
""").replace("{CTA}", cta_box("Đăng ký Lixi88 ngay hôm nay", "Đăng ký qua link chính thức để nhận +88K và được admin hỗ trợ trực tiếp."))

write("gioi-thieu-lixi88/index.html", layout(
    "about", "Giới Thiệu Lixi88 – Nhà Cái Xổ Số 3 Miền Uy Tín Hàng Đầu",
    "Giới thiệu Lixi88: nhà cái mạnh về xổ số 3 miền Bắc Trung Nam, tài xỉu, thể thao, casino, bắn cá, đá gà. Khuyến mãi tặng 15% tiền nạp, nạp rút nhanh.",
    inner("about", "Giới Thiệu Lixi88 – Nhà Cái Cá Cược Trực Tuyến Hàng Đầu Việt Nam",
          "Tổng quan về Lixi88: pháp lý, dịch vụ chính, khuyến mãi và những lý do thành viên lựa chọn nhà cái.", about_content, "Giới thiệu Lixi88"),
    crumbs=[("Giới thiệu Lixi88", PAGES["about"]["path"])],
))

# ================================================================= REGISTER
reg_content = tok("""
<h2>Link Đăng Ký Và Link Chơi Lixi88</h2>
<p>Hãy đăng ký tài khoản theo link chính thức bên dưới để được admin hỗ trợ trực tiếp. Sau khi đăng ký, bạn có thể vào chơi trên <strong>điện thoại</strong> hoặc <strong>máy tính</strong> qua một trong các link đăng nhập.</p>
{CTA0}
<div class="note warn">Chỉ đăng ký và đăng nhập qua các link trên website này. Không nhập mật khẩu hoặc mã OTP trên những đường dẫn không rõ nguồn gốc.</div>

<h2>Hướng Dẫn Đăng Ký Tài Khoản Lixi88 Trong 6 Bước</h2>
<ol class="steps">
<li><strong>Bước 1 – Mở link đăng ký:</strong> bấm nút <a href="[[REG]]" [[EXT]]>Đăng ký +88K</a> để mở trang đăng ký chính thức của Lixi88.</li>
<li><strong>Bước 2 – Tạo tên đăng nhập:</strong> điền tên tài khoản theo định dạng cho phép, tránh trùng với tài khoản đã tồn tại.</li>
<li><strong>Bước 3 – Thiết lập mật khẩu:</strong> tạo mật khẩu đủ mạnh, không dùng chung với tài khoản khác và nhập lại để xác nhận.</li>
<li><strong>Bước 4 – Bổ sung thông tin:</strong> nhập họ tên, số điện thoại tại các trường bắt buộc. Thông tin cần chính xác để thuận tiện khi nạp, rút.</li>
<li><strong>Bước 5 – Xác minh:</strong> kiểm tra lại thông tin, đọc điều khoản và hoàn thành mã xác thực nếu có.</li>
<li><strong>Bước 6 – Hoàn tất:</strong> nhấn xác nhận đăng ký, đăng nhập vào tài khoản và liên hệ admin để được hỗ trợ.</li>
</ol>

<h2>Hướng Dẫn Đăng Nhập Lixi88</h2>
<ol class="steps">
<li><strong>Bước 1:</strong> chọn một trong ba nút <strong>Đăng nhập 1 / 2 / 3</strong>. Nếu link này chậm, hãy thử link khác.</li>
<li><strong>Bước 2:</strong> nhập tên tài khoản cùng mật khẩu đã đăng ký.</li>
<li><strong>Bước 3:</strong> hoàn thành bước xác minh bổ sung nếu được yêu cầu.</li>
<li><strong>Bước 4:</strong> xác nhận đăng nhập và kiểm tra thông tin tài khoản.</li>
</ol>

<h2>Quên Mật Khẩu Hoặc Tài Khoản Bị Khóa Thì Làm Sao?</h2>
<p>Khi không thể đăng nhập, hãy dùng chức năng quên mật khẩu trên trang đăng nhập hoặc <a href="[[P_CT]]">liên hệ admin</a> để được hỗ trợ. Nếu tài khoản bị khóa, hãy đọc kỹ thông báo thay vì liên tục thử đăng nhập. Tuyệt đối không chia sẻ mật khẩu hoặc mã OTP cho người khác.</p>

<h2>Sau Khi Đăng Ký</h2>
<p>Bạn có thể tìm hiểu tiếp <a href="[[P_DEP]]">cách nạp tiền</a> để nhận ưu đãi tặng 15% tiền nạp và <a href="[[P_WD]]">cách rút tiền</a> khi cần.</p>
""").replace("{CTA0}", cta(label="Link đăng nhập Lixi88"))

write("dang-ky-lixi88/index.html", layout(
    "register", "Hướng Dẫn Đăng Ký Lixi88 Nhận +88K Nhanh Chóng, Đơn Giản",
    "Hướng dẫn đăng ký tài khoản Lixi88 từng bước, link đăng ký +88K và link đăng nhập trên điện thoại, máy tính. Được admin hỗ trợ trực tiếp.",
    inner("register", "Hướng Dẫn Đăng Ký Lixi88 Nhận +88K Nhanh Chóng",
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
""").replace("{CTA0}", cta(label="Link đăng nhập Lixi88"))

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
urls = "".join(
    f"  <url>\n    <loc>{url(p['path'])}</loc>\n    <lastmod>{TODAY}</lastmod>\n    <changefreq>{'daily' if k == 'home' else 'weekly'}</changefreq>\n    <priority>{'1.0' if k == 'home' else '0.8'}</priority>\n  </url>\n"
    for k, p in PAGES.items()
)
write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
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
