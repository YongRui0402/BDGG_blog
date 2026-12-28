#!/usr/bin/env python3
"""作品頁上的 GitHub 連結,別人打不打得開。

私有的 repo 或 skill,作者自己登入時看得到,別人看到的是 404,所以這裡用沒有登入的身分去開。
查的是成品裡首頁、3D 列印、工具、Skill 這幾頁的 github.com 連結。

- 404:連結是私有的或打錯了,列出來並以 1 結束
- 連不上、逾時、被限流:不是連結的錯,只印出來提醒,不擋發布

    python3 scripts/check_links.py [成品目錄]
"""

import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from html import unescape
from pathlib import Path

PAGES = ("index.html", "prints/index.html", "tools/index.html", "skills/index.html")
LINK = re.compile(r"""href=["']?(https://github\.com/[^"'\s>]+)""")


def status(url):
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "link-check"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except OSError as e:
        return f"連不上({type(e).__name__})"


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "public")
    urls = {}
    for page in PAGES:
        for u in LINK.findall((root / page).read_text(encoding="utf-8")):
            urls.setdefault(unescape(u), page)
    if not urls:
        print("公開連結檢查:一個 GitHub 連結都沒找到,檢查本身可能壞了")
        return 1
    with ThreadPoolExecutor(8) as pool:
        result = dict(zip(urls, pool.map(status, urls)))
    missing = [u for u, s in result.items() if s == 404]
    unsure = [u for u, s in result.items() if s not in (200, 404)]
    for u in missing:
        print(f"別人打不開(404,私有或打錯):{u}(出現在 {urls[u]})")
    for u in unsure:
        print(f"這次沒查到({result[u]}),不擋發布:{u}")
    if missing:
        return 1
    if len(unsure) == len(urls):
        print("公開連結檢查略過:一個都連不上,這次等於沒查")
        return 0
    print(f"公開連結檢查通過:{len(urls) - len(unsure)} 個 GitHub 連結不登入也打得開")
    return 0


if __name__ == "__main__":
    sys.exit(main())
