#!/usr/bin/env python3
"""手寫字型的精簡版:只留網站上真的用到的字,放在自己的網站上,不連外部服務。

    make fonts                         重新產生 static/fonts/*.woff2(需要網路與 uv)
    python3 scripts/fonts.py --check   檢查有沒有新的字還沒收進字型(make check 會跑)

兩款字型都採 SIL OFL 1.1(static/fonts/LICENSE.txt):
    title.woff2  辰宇落雁體,首頁的標題
    hand.woff2   芫荽,其他手寫感的字
辰宇落雁體保留了字型名稱,改過的版本不能沿用,所以產生時把字型裡的名稱拿掉。
"""
import hashlib
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "static/fonts"
CACHE = ROOT / ".fonts-bin"
CHARS = ROOT / "scripts/fonts-chars.txt"
SOURCES = {
    "title": ("https://raw.githubusercontent.com/Chenyu-otf/chenyuluoyan_thin/%s/ChenYuluoyan-Thin-Monospaced.ttf"
              % "6e36815b0bec9f4f948298698d00b27a5f0b65c1",
              "d8ecd0598634c92f0b29f90aabef8f7916f17aef19b0350883ca7b46979a5373"),
    "hand": ("https://raw.githubusercontent.com/google/fonts/%s/ofl/iansui/Iansui-Regular.ttf"
             % "61193a918601b93757931d73fa2b3fef9f709f0a",
             "6e6340d80d618a42b48ade9370c34fa37a8210750c6fbc8efe65f23716538a2b"),
}
# 日期、數量這些由版型算出來的字,一律收進去
ALWAYS = "".join(map(chr, range(0x20, 0x7F))) + "·–—…“”‘’×→←↓✓✕©、。，．：；！？（）「」『』《》〈〉／～％＋"


def read(path):
    return path.read_text(encoding="utf-8")


def split_post(text):
    """回傳 (front matter, 內文)。"""
    m = re.match(r"---\n(.*?)\n---\n?(.*)", text, re.S)
    return (m.group(1), m.group(2)) if m else ("", text)


def used():
    """網站上會用手寫字型顯示的字。文章的內文用一般字體,只收標題。"""
    title, hand = [ALWAYS], [ALWAYS]
    for p in sorted((ROOT / "content").rglob("*.md")):
        front, body = split_post(read(p))
        title += re.findall(r"^(?:title|tags):(.*)$", front, re.M)
        hand.append(re.sub(r"^\s*#.*$", "", front, flags=re.M))
        is_post = p.relative_to(ROOT / "content").parts[0] == "posts" and p.name != "_index.md"
        hand += re.findall(r"^#+ .*$", body, re.M) if is_post else [body]
    for p in sorted((ROOT / "data").glob("*.toml")):
        text = re.sub(r"^#.*$", "", read(p), flags=re.M)
        hand.append(text)
        title += re.findall(r"^(?:name|title) = (.*)$", text, re.M)
    conf = re.findall(r'^\s*(?:title|name|tagline|description|author) = "(.*)"', read(ROOT / "hugo.toml"), re.M)
    title += conf
    hand += conf
    for p in sorted((ROOT / "layouts").rglob("*.html")):
        text = re.sub(r"\{\{-?\s*/\*.*?\*/\s*-?\}\}", "", read(p), flags=re.S)
        hand.append(text)
        if p.name in ("index.html", "footer.html"):
            title.append(text)
    for p in sorted((ROOT / "assets/js").glob("*.js")):
        text = re.sub(r"/\*.*?\*/", "", read(p), flags=re.S)
        hand.append(re.sub(r"(^|\s)//.*$", "", text, flags=re.M))
    pick = lambda parts: "".join(sorted(c for c in set("".join(parts)) if c.isprintable()))
    return {"title": pick(title), "hand": pick(hand)}


def saved():
    if not CHARS.exists():
        return {}
    return dict(line.split("\t", 1) for line in read(CHARS).rstrip("\n").split("\n"))


def check():
    have, bad = saved(), False
    for name, chars in used().items():
        missing = sorted(set(chars) - set(have.get(name, "")))
        if missing or not (OUT / f"{name}.woff2").exists():
            bad = True
            print(f"static/fonts/{name}.woff2 少了這些字:{''.join(missing)}")
    if bad:
        print("請跑 make fonts,再把 static/fonts 與 scripts/fonts-chars.txt 一起 commit")
        return 1
    print("字型檢查通過:標題與說明用到的字都收進字型了")
    return 0


def source(name):
    url, want = SOURCES[name]
    path = CACHE / f"{name}.ttf"
    if not path.exists():
        CACHE.mkdir(exist_ok=True)
        path.write_bytes(urllib.request.urlopen(url, timeout=120).read())
    if hashlib.sha256(path.read_bytes()).hexdigest() != want:
        path.unlink()
        sys.exit(f"{url} 的內容和預期的不同,已刪掉下載的檔案")
    return path


def build():
    chars = used()
    OUT.mkdir(parents=True, exist_ok=True)
    for name, text in chars.items():
        out = OUT / f"{name}.woff2"
        subprocess.run(["uvx", "-q", "--from", "fonttools[woff]==4.60.1", "pyftsubset", str(source(name)), f"--text={text}",
                        "--flavor=woff2", "--name-IDs=0,13,14", f"--output-file={out}"], check=True)
        print(f"{out.relative_to(ROOT)}:{len(text)} 個字,{out.stat().st_size // 1024} KB")
    CHARS.write_text("".join(f"{k}\t{v}\n" for k, v in chars.items()), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(check() if "--check" in sys.argv[1:] else build())
