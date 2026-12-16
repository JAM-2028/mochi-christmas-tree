#!/usr/bin/env python3
"""把上游 mochi-tree/index.html 改写成「浪漫星夜」版本。

用法：
    python tools/apply_night.py

流程：拉取上游 index.html → 按 tools/night_ops.txt 的行级改动重写 → 校验 sha256 → 写出 index.html。
上游更新导致行号对不上、或结果哈希不对，脚本都会直接失败，不会写出坏页面。
"""
import hashlib
import io
import os
import sys
import urllib.request
import zipfile

UPSTREAM_RAW = "https://raw.githubusercontent.com/xjsbx8/mochi-tree/main/index.html"
UPSTREAM_ZIP = "https://codeload.github.com/xjsbx8/mochi-tree/zip/refs/heads/main"

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def fetch_upstream():
    override = os.environ.get("UPSTREAM_FILE")
    if override:
        with open(override, "rb") as f:
            return f.read()

    try:
        req = urllib.request.Request(UPSTREAM_RAW, headers={"User-Agent": "night-build"})
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.read()
    except Exception as exc:  # noqa: BLE001
        print(f"[warn] raw 拉取失败（{exc}），改用 zip 包")

    req = urllib.request.Request(UPSTREAM_ZIP, headers={"User-Agent": "night-build"})
    with urllib.request.urlopen(req, timeout=120) as r:
        blob = r.read()
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        name = next(n for n in z.namelist() if n.endswith("/index.html"))
        return z.read(name)


def load_ops(path):
    base_lines = None
    expect = None
    ops = []
    current = None
    with open(path, encoding="utf-8") as f:
        for line in f.read().split("\n"):
            if line.startswith("#BASE_LINES"):
                base_lines = int(line.split()[1])
            elif line.startswith("#SHA256"):
                expect = line.split()[1].strip()
            elif line.startswith("@@OP "):
                _, a, b = line.split()
                current = {"a": int(a), "b": int(b), "t": []}
            elif line == "@@END@@":
                if current is not None:
                    ops.append({"a": current["a"], "b": current["b"], "t": "\n".join(current["t"])})
                current = None
            elif current is not None:
                current["t"].append(line)
    if base_lines is None or expect is None or not ops:
        raise SystemExit("night_ops.txt 格式不完整")
    return base_lines, expect, ops


def main():
    base_lines, expect, ops = load_ops(os.path.join(HERE, "night_ops.txt"))

    base = fetch_upstream().replace(b"\r\n", b"\n").decode("utf-8")
    lines = base.split("\n")
    if len(lines) != base_lines:
        raise SystemExit(
            f"上游行数变了：期望 {base_lines}，实际 {len(lines)}。"
            "上游 index.html 可能已更新，需要重新生成 tools/night_ops.txt。"
        )

    out = []
    cursor = 0
    for op in ops:
        start, end = op["a"], op["b"]
        if start < cursor or end < start:
            raise SystemExit("night_ops.txt 的行区间顺序不合法")
        out.extend(lines[cursor:start])
        if op["t"]:
            out.extend(op["t"].split("\n"))
        cursor = end
    out.extend(lines[cursor:])

    result = "\n".join(out)
    digest = hashlib.sha256(result.encode("utf-8")).hexdigest()
    if digest != expect:
        raise SystemExit(f"结果哈希不符：{digest} != {expect}，已中止，未写入 index.html")

    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(result)

    print(f"index.html 已生成：{len(result.encode('utf-8'))} 字节，sha256={digest}")


if __name__ == "__main__":
    main()
