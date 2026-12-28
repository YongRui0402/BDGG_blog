#!/usr/bin/env python3
"""作品照片的整理與檢查。

    python3 scripts/photos.py            整理:照拍攝方向轉正、長邊縮到 2000px、拿掉 EXIF(需要 Pillow)
    python3 scripts/photos.py --check    只檢查,不改檔案(make check 跑這個,只用標準函式庫)

為什麼要檢查:手機照片的 EXIF 可能記著拍攝地點的經緯度。網頁上的圖是重新產生的、不帶 EXIF,
但這個 repo 是公開的,原檔在 GitHub 上任何人都下載得到。
"""

import struct
import sys
from pathlib import Path

ROOTS = ("content", "assets")
PHOTO = {".jpg", ".jpeg", ".png", ".webp"}
# iPhone 預設的格式,Hugo 與多數瀏覽器都讀不了
UNSUPPORTED = {".heic", ".heif"}
MAX_SIDE = 2000
GPS_TAG = 0x8825


def exif_blocks(data):
    """取出 JPEG、PNG、WebP 裡的 EXIF 區塊(TIFF 格式的 bytes)。"""
    if data[:2] == b"\xff\xd8":
        i = 2
        while i + 4 <= len(data) and data[i] == 0xFF:
            marker, size = data[i + 1], struct.unpack(">H", data[i + 2:i + 4])[0]
            if marker == 0xDA:
                break
            body = data[i + 4:i + 2 + size]
            if marker == 0xE1 and body[:6] == b"Exif\0\0":
                yield body[6:]
            i += 2 + size
    elif data[:8] == b"\x89PNG\r\n\x1a\n":
        i = 8
        while i + 8 <= len(data):
            size, kind = struct.unpack(">I4s", data[i:i + 8])
            if kind == b"eXIf":
                yield data[i + 8:i + 8 + size]
            i += 12 + size
    elif data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        i = 12
        while i + 8 <= len(data):
            kind, size = struct.unpack("<4sI", data[i:i + 8])
            if kind == b"EXIF":
                yield data[i + 8:i + 8 + size].removeprefix(b"Exif\0\0")
            i += 8 + size + size % 2


def has_location(data):
    for tiff in exif_blocks(data):
        order = {b"II": "<", b"MM": ">"}.get(tiff[:2])
        if not order or len(tiff) < 8:
            continue
        start = struct.unpack(order + "I", tiff[4:8])[0]
        if start + 2 > len(tiff):
            continue
        count = struct.unpack(order + "H", tiff[start:start + 2])[0]
        for n in range(count):
            entry = tiff[start + 2 + n * 12:start + 4 + n * 12]
            if len(entry) == 2 and struct.unpack(order + "H", entry)[0] == GPS_TAG:
                return True
    return False


def check(files):
    problems = []
    for f in files:
        if f.suffix.lower() in UNSUPPORTED:
            problems.append(f"{f}:HEIC 格式網頁不能用,先轉成 JPG")
        elif f.suffix.lower() in PHOTO and has_location(f.read_bytes()):
            problems.append(f"{f}:照片裡有拍攝地點,跑 make photos 拿掉")
    return problems


def tidy(files):
    from PIL import Image, ImageOps

    for f in files:
        if f.suffix.lower() not in PHOTO:
            continue
        with Image.open(f) as im:
            fmt, icc = im.format, im.info.get("icc_profile")
            if max(im.size) <= MAX_SIDE and not im.getexif():
                continue
            out = ImageOps.exif_transpose(im)
        out.thumbnail((MAX_SIDE, MAX_SIDE))
        clean = Image.new(out.mode, out.size)
        if out.mode == "P":
            clean = out.convert("RGBA")
            clean.info.clear()
        else:
            clean.paste(out)
        extra = {} if fmt == "PNG" else {"quality": 88}
        if icc:
            extra["icc_profile"] = icc
        clean.save(f, fmt, **extra)
        print(f"整理好了:{f}({clean.width}×{clean.height})")


def main():
    files = sorted(p for r in ROOTS for p in Path(r).rglob("*") if p.is_file())
    if "--check" not in sys.argv[1:]:
        tidy(files)
    problems = check(files)
    for p in problems:
        print("照片檢查沒過 ——", p)
    if not problems:
        print("照片檢查通過:沒有拍攝地點,也沒有網頁不能用的格式")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
