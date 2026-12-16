#!/usr/bin/env python3
"""生成 photos.js：把四张圣诞场景照片压成小图，base64 内嵌。

用法：
    python tools/make_photos.py

照片默认从下面四个公开链接拉取（AI 生成的圣诞场景图）。
想换成自己的照片：把图片放到 photos/p1.png…p4.png，脚本会优先用本地文件。
任何一步失败都会写出空数组，页面自动回落到内置光斑底纹，不会白屏。
"""
import base64
import io
import os
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__))

REMOTE = [
    "https://aka.doubaocdn.com/s/C8T245GDKP",
    "https://aka.doubaocdn.com/s/yMwyYWEhpp",
    "https://aka.doubaocdn.com/s/UKGnacNBp0",
    "https://aka.doubaocdn.com/s/RftdFYFCLA",
]

WIDTH = 240
QUALITY = 72


def load_bytes(idx):
    for ext in ("png", "jpg", "jpeg", "webp"):
        local = os.path.join(ROOT, "photos", f"p{idx}.{ext}")
        if os.path.exists(local):
            with open(local, "rb") as f:
                return f.read()
    req = urllib.request.Request(REMOTE[idx - 1], headers={"User-Agent": "night-build"})
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.read()


def to_webp(raw):
    from PIL import Image

    img = Image.open(io.BytesIO(raw))
    img = img.convert("RGB")
    w, h = img.size
    if w > WIDTH:
        img = img.resize((WIDTH, max(1, round(h * WIDTH / w))), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="WEBP", quality=QUALITY, method=6)
    return buf.getvalue()


def main():
    entries = []
    for i in range(1, 5):
        try:
            entries.append("data:image/webp;base64," + base64.b64encode(to_webp(load_bytes(i))).decode())
        except Exception as exc:  # noqa: BLE001
            print(f"[warn] 第 {i} 张照片处理失败：{exc}")

    body = "// 相框照片（base64 内嵌，由 tools/make_photos.py 生成）\n"
    body += "window.MOCHI_PHOTOS = [\n"
    body += ",\n".join(f'  "{e}"' for e in entries)
    body += "\n];\n"

    out = os.path.join(ROOT, "photos.js")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(body)
    print(f"photos.js 已生成：{len(entries)} 张，{len(body.encode('utf-8'))} 字节")


if __name__ == "__main__":
    main()
