#!/usr/bin/env python3
"""
Tạo bản xem thử cho khách để đẩy lên GitHub Pages (thư mục _github-pages/).

    python3 -I make_preview.py https://TEN-GITHUB.github.io/TEN-REPO

- Chạy build với tên miền xem thử, thêm tiền tố /TEN-REPO cho mọi đường dẫn (GitHub Pages dạng project).
- Gắn noindex, nofollow + robots.txt chặn: bản xem thử không bị Google lập chỉ mục trùng với lixiblog.com.
- Không đưa build.py, ảnh gốc (_nguon-anh) hay file .htaccess/_headers lên GitHub.
"""
import os, re, shutil, subprocess, sys
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "_github-pages")
site = sys.argv[1].rstrip("/")
base = urlparse(site).path.rstrip("/")  # "/ten-repo" (rỗng nếu là user-site hoặc tên miền riêng)

# giữ lại .git nếu đã có
keep = os.path.join(OUT, ".git")
tmp_git = None
if os.path.isdir(keep):
    tmp_git = os.path.join(HERE, ".git_preview_keep")
    shutil.rmtree(tmp_git, ignore_errors=True)
    shutil.move(keep, tmp_git)
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
if tmp_git:
    shutil.move(tmp_git, keep)

env = dict(os.environ, OUT_DIR=OUT, NOINDEX_ALL="1")
subprocess.run([sys.executable, "-I", os.path.join(HERE, "build.py"), site], check=True, env=env)
shutil.copytree(os.path.join(HERE, "assets"), os.path.join(OUT, "assets"))

PAGES = r"(?:assets/|gioi-thieu-lixi88/|dang-ky-lixi88/|nap-tien-lixi88/|rut-tien-lixi88/|lien-he-lixi88/)"
if base:
    pat = re.compile(r"(?<![A-Za-z0-9:/._-])/(?=" + PAGES + ")")
    for root, _, files in os.walk(OUT):
        if ".git" in root.split(os.sep):
            continue
        for f in files:
            if f.endswith((".html", ".css")):
                fp = os.path.join(root, f)
                t = open(fp, encoding="utf8").read()
                t = pat.sub(base + "/", t)
                t = t.replace('href="/"', f'href="{base}/"').replace('href="/#', f'href="{base}/#')
                open(fp, "w", encoding="utf8").write(t)

for f in ("sitemap.xml", "_headers", ".htaccess"):
    fp = os.path.join(OUT, f)
    if os.path.exists(fp):
        os.remove(fp)
open(os.path.join(OUT, "robots.txt"), "w").write("User-agent: *\nDisallow: /\n")
open(os.path.join(OUT, ".nojekyll"), "w").write("")
print("Xong ->", OUT, "| tiền tố:", base or "(không)")
