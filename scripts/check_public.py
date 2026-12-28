#!/usr/bin/env python3
"""成品檢查:建好的 public/ 放到 GitHub Pages 的子路徑底下會不會壞。

檢查四件事:

1. 站內連結(href 與 src)都落在站台的子路徑底下,指向成品裡真的存在的檔案,而且不是空的。
   子路徑從 hugo.toml 的 baseURL 取,例如 /BDGG_blog/;放在網域根時就是 /。
   寫成 href="/tags/" 的連結建置時不會報錯,放上子路徑才會壞,所以要在這裡擋。
   寫了主機的站內連結(例如 canonical)還要和 baseURL 同一種協定,不能是 http://。
   搜尋用的兩種網址也算站內連結:搜尋框交給腳本的索引檔位置(data-index),
   以及搜尋索引 index.json 裡每一篇文章的網址 —— 那些是瀏覽器裡的腳本在讀,HTML 裡看不到。
   索引裡的網址要從網域根寫起(404 頁會出現在任意深度的網址上),索引本身要是解析得了的 JSON。
2. 給站外讀的網址是站台底下的完整網址,而且成品裡有它:
   - 社群分享用的 <meta property="og:url"> 與 <meta property="og:image">
   - RSS feed 裡的每一個網址:頻道與每一篇的連結、feed 自己的網址(要等於它實際的位置)、
     全文裡的連結與圖片
   - sitemap.xml 列出的每一個網址(<loc>)
   - robots.txt 裡出現的每一個網址(Sitemap 那一行)
   這些網址由社群平台、閱讀器與搜尋引擎在站外讀,寫成相對路徑、http:// 或指到子路徑之外就抓不到。
   另外,一頁的 canonical 與 og:url 講的是「這一頁自己的網址」,要等於它在成品裡實際的位置 ——
   分頁的第 2 頁寫成第 1 頁的網址,連結檢查看不出來(那個網址確實存在)。
   Hugo 產生的轉址頁(<meta http-equiv="refresh">)例外,它的 canonical 本來就指向別頁。
   feed 與 sitemap 本身也要是解析得了的 XML。
   (sitemap 與 feed 的 xmlns 是 http:// 開頭的命名空間名稱,不是連結,所以檢查的是上面列的那些值,
   不是在整個檔案裡找 http:// 這個字串。)
3. 成品裡沒有草稿標記(class 含 draft-tag 的元素),搜尋索引裡也沒有草稿。
   正式建置本來就不會產出草稿;這是 --buildDrafts 被誤加時的保險。
4. 成品的任何檔案都不含 192.168. 這個字串。

用法:
    python3 scripts/check_public.py [成品目錄] [--base-url 網址]

只用 Python 標準函式庫。有問題就逐條列出並以 1 結束。
"""

import argparse
import json
import re
import sys
import tomllib
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

DRAFT_CLASS = "draft-tag"
# 和這個站同一個網域、但屬於別的專案的站。只有寫完整 https 網址連過去才放行;
# 一律逐一列出,不能放寬成「子路徑之外都算站外」—— 那會放過漏寫子路徑的壞連結。
OTHER_SITES = ("/metro-stamp/",)
# 值是站內網址的屬性。data-index 是搜尋框交給腳本的索引檔位置(layouts/partials/search-form.html)
URL_ATTRS = {"href", "src", "data-index"}
# 搜尋索引:首頁的 JSON 輸出(layouts/index.json)
SEARCH_INDEX = "index.json"
PRIVATE_IP = b"192.168."
# 不是「連到某個頁面」的網址,不檢查
SKIP_SCHEMES = {"mailto", "tel", "data", "javascript"}
# content 是網址的 <meta>:社群平台會去抓,一定要是站台底下的完整網址
URL_META = {"og:url", "og:image"}
ATOM_LINK = "{http://www.w3.org/2005/Atom}link"
CONTENT_ENCODED = "{http://purl.org/rss/1.0/modules/content/}encoded"
SITEMAP_NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
ABSOLUTE_URL = re.compile(r"https?://\S+")


class PageScan(HTMLParser):
    """收集一個 HTML 檔裡所有的 href / src、分享用 meta 裡的網址,以及有沒有草稿標記。"""

    def __init__(self):
        super().__init__()
        self.urls = []
        self.site_urls = []
        # 這一頁說「我自己的網址是這個」的地方:(出處, 網址)
        self.own_urls = []
        self.is_redirect = False
        self.has_draft = False

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if tag == "meta" and attr.get("property") in URL_META:
            self.site_urls.append((attr.get("content") or "").strip())
        if tag == "meta" and attr.get("property") == "og:url":
            self.own_urls.append(("og:url", (attr.get("content") or "").strip()))
        if tag == "link" and "canonical" in (attr.get("rel") or "").split():
            self.own_urls.append(("canonical", (attr.get("href") or "").strip()))
        if tag == "meta" and (attr.get("http-equiv") or "").lower() == "refresh":
            self.is_redirect = True
        for name, value in attrs:
            # --minify 會把 href="" 縮成沒有值的 href,解析出來是 None,要當成空字串一起擋
            value = value or ""
            if name in URL_ATTRS:
                self.urls.append(value.strip())
            elif name == "class" and DRAFT_CLASS in value.split():
                self.has_draft = True


def target_exists(public, rel):
    """rel 是去掉子路徑之後的路徑。目錄要有 index.html 才算存在。"""
    target = public / rel
    if rel == "" or rel.endswith("/") or target.is_dir():
        return (target / "index.html").is_file()
    return target.is_file()


def site_url_problem(public, url, base, base_path):
    """url 應該是站台底下的完整網址,而且成品裡有它。有問題回傳說明,沒問題回傳 None。"""
    parts = urlsplit(url)
    root = f"{base.scheme}://{base.netloc}{base_path}"
    if parts.scheme != base.scheme or parts.netloc != base.netloc:
        return f"{url!r} 不是 {root} 開頭的完整網址"
    path = unquote(parts.path or "/")
    if not path.startswith(base_path):
        return f"{url!r} 落在 {base_path} 之外"
    if not target_exists(public, path.removeprefix(base_path)):
        return f"{url!r} 指向不存在的檔案"
    return None


def check_links(public, html_file, urls, base, base_path):
    """回傳 (站內連結數, 問題清單)。"""
    rel_file = html_file.relative_to(public).as_posix()
    # 這個檔案在站上的網址;相對連結要以它為基準解析
    page_path = base_path + rel_file.removesuffix("index.html")
    internal = 0
    problems = []

    for url in urls:
        if not url:
            # 選單的 pageRef 指向不存在的頁面時,Hugo 不報錯,只給空字串
            problems.append(f"{rel_file}: 有一個空的 href、src 或 data-index")
            continue
        if url.startswith("#"):
            continue
        parts = urlsplit(url)
        if parts.scheme in SKIP_SCHEMES:
            continue
        if parts.netloc:
            if parts.netloc != base.netloc:
                continue  # 站外連結
            if parts.scheme and parts.scheme != base.scheme:
                problems.append(
                    f"{rel_file}: 站內連結 {url!r} 用的是 {parts.scheme}://,"
                    f"應該和 baseURL 一樣是 {base.scheme}://"
                )
                continue
            path = parts.path or "/"
            if parts.scheme and path.startswith(OTHER_SITES):
                continue  # 同網域的別的專案
        else:
            path = urlsplit(urljoin(page_path, url)).path

        internal += 1
        path = unquote(path)
        if path == base_path.rstrip("/"):
            path = base_path
        if not path.startswith(base_path):
            problems.append(
                f"{rel_file}: 站內連結 {url!r} 落在 {base_path} 之外"
            )
        elif not target_exists(public, path.removeprefix(base_path)):
            problems.append(f"{rel_file}: 連結 {url!r} 指向不存在的檔案")

    return internal, problems


def check_feed(public, rel, root, base, base_path):
    """RSS feed 是給站外的閱讀器讀的,裡面每一個網址都要是完整網址。回傳 (網址數, 問題清單)。"""
    count = 0
    problems = []

    def must_be_site_url(url, what):
        nonlocal count
        count += 1
        problem = site_url_problem(public, (url or "").strip(), base, base_path)
        if problem:
            problems.append(f"{rel}: {what} {problem}")

    own_url = f"{base.scheme}://{base.netloc}{base_path}{rel}"
    for el in root.iter():
        if el.tag == "link":
            must_be_site_url(el.text, "<link>")
        elif el.tag == "guid" and el.get("isPermaLink") != "false":
            must_be_site_url(el.text, "<guid>")
        elif el.tag == ATOM_LINK and el.get("rel") == "self":
            count += 1
            if el.get("href") != own_url:
                problems.append(
                    f"{rel}: feed 自己的網址寫成 {el.get('href')!r},應該是 {own_url!r}"
                )
        elif el.tag in ("description", CONTENT_ENCODED):
            # 內容是 HTML。閱讀器不知道它原本在哪一頁,相對路徑(含 #錨點)沒有東西可以對
            scan = PageScan()
            scan.feed(el.text or "")
            for url in scan.urls:
                parts = urlsplit(url)
                if parts.scheme in SKIP_SCHEMES:
                    continue
                if not (parts.scheme and parts.netloc):
                    count += 1
                    problems.append(f"{rel}: 內文裡的 {url!r} 不是完整網址,閱讀器裡會壞")
                elif parts.netloc == base.netloc:
                    must_be_site_url(url, "內文裡的")

    return count, problems


def check_search_index(public, rel, data, base_path):
    """搜尋索引是瀏覽器裡的腳本在讀的:每一篇的網址要打得開,而且不能有草稿。回傳 (網址數, 問題清單)。"""
    try:
        entries = json.loads(data)
    except ValueError as error:
        return 0, [f"{rel}: 不是合法的 JSON({error})"]
    if not isinstance(entries, list) or not all(isinstance(e, dict) for e in entries):
        return 0, [f"{rel}: 應該是一個陣列,每一筆是一篇文章"]

    problems = []
    for number, entry in enumerate(entries, 1):
        what = f"{rel}: 第 {number} 筆({entry.get('t')!r})"
        if entry.get("dr"):
            problems.append(f"{what}是草稿")
        url = entry.get("u")
        if not isinstance(url, str) or not url:
            problems.append(f"{what}沒有網址")
            continue
        # 搜尋結果會出現在 404 頁,那一頁的網址可以是任意深度,所以一定要從網域根寫起
        path = unquote(urlsplit(url).path)
        if urlsplit(url).netloc or not path.startswith(base_path):
            problems.append(f"{what}的網址 {url!r} 落在 {base_path} 之外")
        elif not target_exists(public, path.removeprefix(base_path)):
            problems.append(f"{what}的網址 {url!r} 指向不存在的檔案")
    return len(entries), problems


def check(public, base_url):
    """回傳 (統計, 問題清單)。"""
    public = Path(public)
    base = urlsplit(base_url)
    base_path = base.path if base.path.endswith("/") else base.path + "/"
    stats = {"files": 0, "html": 0, "links": 0, "site_urls": 0}
    problems = []

    if not (public / "index.html").is_file():
        return stats, [f"{public}/index.html 不存在 —— 還沒建置,或建置沒有產出首頁"]

    for path in sorted(p for p in public.rglob("*") if p.is_file()):
        stats["files"] += 1
        rel = path.relative_to(public).as_posix()
        data = path.read_bytes()

        for lineno, line in enumerate(data.splitlines(), 1):
            if PRIVATE_IP in line:
                problems.append(f"{rel}:{lineno}: 含有 {PRIVATE_IP.decode()}")

        if path.suffix == ".xml":
            try:
                root = ET.fromstring(data)
            except ET.ParseError as error:
                problems.append(f"{rel}: 不是合法的 XML({error})")
                continue
            if root.tag == "rss":
                count, found = check_feed(public, rel, root, base, base_path)
                stats["site_urls"] += count
                problems.extend(found)
            elif root.tag.startswith(SITEMAP_NS):
                for loc in root.iter(SITEMAP_NS + "loc"):
                    stats["site_urls"] += 1
                    url = (loc.text or "").strip()
                    problem = site_url_problem(public, url, base, base_path)
                    if problem:
                        problems.append(f"{rel}: <loc> {problem}")
            continue

        if rel == SEARCH_INDEX:
            count, found = check_search_index(public, rel, data, base_path)
            stats["links"] += count
            problems.extend(found)
            continue

        if rel == "robots.txt":
            for url in ABSOLUTE_URL.findall(data.decode("utf-8", errors="replace")):
                stats["site_urls"] += 1
                problem = site_url_problem(public, url, base, base_path)
                if problem:
                    problems.append(f"{rel}: {problem}")
            continue

        if path.suffix != ".html":
            continue
        stats["html"] += 1
        scan = PageScan()
        scan.feed(data.decode("utf-8", errors="replace"))
        if scan.has_draft:
            problems.append(f"{rel}: 有草稿標記(class 含 {DRAFT_CLASS})")
        count, found = check_links(public, path, scan.urls, base, base_path)
        stats["links"] += count
        problems.extend(found)
        for url in scan.site_urls:
            stats["site_urls"] += 1
            problem = site_url_problem(public, url, base, base_path)
            if problem:
                problems.append(f"{rel}: 分享用的 meta {problem}")
        if not scan.is_redirect:
            own_url = f"{base.scheme}://{base.netloc}{base_path}{rel.removesuffix('index.html')}"
            for what, url in scan.own_urls:
                # 網址本身有問題(http://、子路徑之外、檔案不存在)上面已經報過,不重複報
                if site_url_problem(public, url, base, base_path) is None and unquote(url) != own_url:
                    problems.append(
                        f"{rel}: {what} 寫成 {url!r},應該是這一頁自己的網址 {own_url!r}"
                    )

    return stats, problems


def base_url_from_config(config="hugo.toml"):
    with open(config, "rb") as f:
        return tomllib.load(f)["baseURL"]


def main():
    parser = argparse.ArgumentParser(description="檢查 Hugo 的建置成品")
    parser.add_argument("public", nargs="?", default="public", help="成品目錄")
    parser.add_argument("--base-url", help="站台網址;省略時讀 hugo.toml 的 baseURL")
    args = parser.parse_args()

    base_url = args.base_url or base_url_from_config()
    stats, problems = check(args.public, base_url)

    if problems:
        print(f"成品檢查沒過({len(problems)} 個問題):", file=sys.stderr)
        for problem in problems:
            print(f"  ✗ {problem}", file=sys.stderr)
        return 1

    print(
        f"成品檢查通過:{stats['files']} 個檔案、{stats['html']} 個 HTML、"
        f"{stats['links']} 個站內連結、{stats['site_urls']} 個給站外讀的網址,"
        f"都在 {urlsplit(base_url).path} 底下"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
