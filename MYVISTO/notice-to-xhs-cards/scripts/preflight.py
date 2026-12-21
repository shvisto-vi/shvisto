#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Preflight for 小红书 notice cards: copy length, banned words, sensitive numbers, image meta.

Usage:
    python preflight.py --md 文案.md --images /workspace --prefix 金山区寒假转学
Exit code 1 when any HIGH issue is found.
"""
import argparse
import glob
import json
import re
import sys
from pathlib import Path

BANNED = [
    "最好", "最佳", "最强", "最牛", "全网最", "顶级", "国家级", "绝对", "100%",
    "保证", "保过", "稳过", "必看", "震惊", "速看", "必转", "根治", "治愈",
]
BANNED_RE = [("第一", re.compile(r"第一(?!条|次|步|名|学期|时间|阶段|个|批|天|周|年|页|张|部分|款|项|句|种)"))]
LOW_BANNED = ["脱敏", "掩码"]
PHONE = re.compile(r"1[3-9]\d{9}")
IDCARD = re.compile(r"\b\d{17}[\dXx]\b")
LONGNUM = re.compile(r"\d{7,}")


def section(md, name):
    m = re.search(rf"^##\s*[^\n]*{name}[^\n]*\n(.*?)(?=^---\s*$|^##\s|\Z)", md, re.M | re.S)
    return m.group(1).strip() if m else ""


def count_chars(text):
    return len(re.sub(r"\s+", "", text))


def check_md(md_path, max_chars=1000, max_title=20):
    md = Path(md_path).read_text(encoding="utf-8")
    issues = []
    body = section(md, "正文")
    if not body:
        issues.append(("HIGH", "正文", "找不到 '## 二、正文' 区段"))
    n = count_chars(body)
    if n > max_chars:
        issues.append(("HIGH", "字数", f"正文 {n} 字，超过 {max_chars}"))

    title = None
    for line in md.splitlines():
        if "主标题" in line:
            title = re.split(r"[：:]", line, 1)[1].strip().strip("*").strip()
            title = re.sub(r"[（(]\s*\d+\s*字[）)]\s*$", "", title).strip("*").strip()
            break
    if title:
        tl = len(re.sub(r"\s+", "", title))
        if tl > max_title:
            issues.append(("HIGH", "标题", f"主标题 {tl} 字，超过 {max_title}: {title}"))
    else:
        issues.append(("LOW", "标题", "未找到 '主标题：' 行，标题长度未检查"))

    # 只扫成品区（核对表/审查表里会引用这些词，不算）
    copy_zone = re.split(r"^##\s*[^\n]*(?:核对|合规|审查)[^\n]*$", md, maxsplit=1, flags=re.M)[0]
    for w in BANNED:
        if w in copy_zone:
            issues.append(("HIGH", "违禁词", f"出现「{w}」"))
    for w, rx in BANNED_RE:
        m2 = rx.search(copy_zone)
        if m2:
            issues.append(("HIGH", "违禁词", f"出现「{m2.group(0)}」"))
    for w in LOW_BANNED:
        if w in copy_zone:
            issues.append(("LOW", "措辞", f"成品出现「{w}」字样"))

    # 扫描前剔除 URL（路径里的日期串如 /20261218/ 不是号码）
    scan = re.sub(r"https?://[^\s)>\]]+", " ", md)
    for m in PHONE.finditer(scan):
        issues.append(("HIGH", "手机号", m.group(0)))
    for m in IDCARD.finditer(scan):
        issues.append(("HIGH", "身份证号", m.group(0)))
    for m in LONGNUM.finditer(scan):
        s = max(0, m.start() - 10)
        issues.append(("HIGH", "连续数字", f"{m.group(0)} … {scan[s:m.end()+10]!r}"))

    # 标题自然段 / 模块粗看
    paras = [p.strip() for p in body.split("\n") if p.strip()]
    if len(paras) < 4:
        issues.append(("LOW", "结构", f"正文自然段过少（{len(paras)}），检查钩子/模块/总结/互动是否齐全"))
    return {"body_chars": n, "title": title, "title_len": len(title) if title else None, "issues": issues}


def png_chunks(path):
    import struct

    data = Path(path).read_bytes()
    pos = 8
    chunks = []
    while pos + 8 <= len(data):
        ln = struct.unpack(">I", data[pos:pos + 4])[0]
        typ = data[pos + 4:pos + 8].decode("latin1")
        chunks.append(typ)
        pos += 12 + ln
    return chunks


def jpeg_segments(path):
    import struct

    d = Path(path).read_bytes()
    segs = []
    i = 2
    while i + 4 <= len(d) and d[i] == 0xFF:
        m = d[i + 1]
        if m == 0xD9:
            break
        ln = struct.unpack(">H", d[i + 2:i + 4])[0]
        name = {0xE0: "APP0/JFIF", 0xE1: "APP1/EXIF", 0xE2: "APP2/ICC", 0xED: "APP13/PS", 0xEE: "APP14/Adobe"}.get(m, f"APP/0x{m:02X}")
        segs.append(name)
        if m == 0xDA:
            break
        i += 2 + ln
    return segs


def check_images(images_dir, prefix, expect=None):
    from PIL import Image

    issues = []
    files = sorted(
        glob.glob(str(Path(images_dir) / f"{prefix}*.png")) + glob.glob(str(Path(images_dir) / f"{prefix}*.jpg"))
    )
    if not files:
        issues.append(("HIGH", "图片", f"{images_dir} 下未找到 {prefix}*"))
        return {"count": 0, "files": [], "issues": issues}
    rows = []
    for f in files:
        im = Image.open(f)
        row = {"file": Path(f).name, "size": list(im.size), "format": im.format}
        if expect and tuple(im.size) != tuple(expect):
            issues.append(("HIGH", "尺寸", f"{Path(f).name}: {im.size} != {expect}"))
        if im.format == "PNG":
            ch = png_chunks(f)
            extra = sorted(set(ch) - {"IHDR", "IDAT", "IEND", "PLTE", "tRNS", "gAMA", "pHYs", "cHRM", "sRGB", "iCCP"})
            row["meta"] = extra or "none"
            if extra:
                issues.append(("LOW", "元数据", f"{Path(f).name}: {extra}"))
        else:
            segs = jpeg_segments(f)
            row["segments"] = segs
            if any(s.startswith("APP1") or s.startswith("APP2") or "APP13" in s for s in segs):
                issues.append(("LOW", "元数据", f"{Path(f).name}: {segs}"))
        rows.append(row)
    return {"count": len(files), "files": rows, "issues": issues}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", required=True)
    ap.add_argument("--images", default="/workspace")
    ap.add_argument("--prefix", required=True)
    ap.add_argument("--max-chars", type=int, default=1000)
    ap.add_argument("--max-title", type=int, default=20)
    ap.add_argument("--size", default="1242x1660", help="expected WxH, or empty to skip")
    args = ap.parse_args()

    expect = tuple(int(x) for x in args.size.lower().split("x")) if args.size else None
    res_md = check_md(args.md, args.max_chars, args.max_title)
    res_img = check_images(args.images, args.prefix, expect)
    issues = res_md["issues"] + res_img["issues"]

    print(f"正文 {res_md['body_chars']} 字（上限 {args.max_chars}）｜标题：{res_md['title']}（{res_md['title_len']} 字）")
    print(f"图片 {res_img['count']} 张" + (f"，尺寸 {expect}" if expect else ""))
    high = [x for x in issues if x[0] == "HIGH"]
    low = [x for x in issues if x[0] != "HIGH"]
    if high:
        print("\n[HIGH]")
        for lv, k, msg in high:
            print(f"  - {k}: {msg}")
    if low:
        print("\n[LOW]")
        for lv, k, msg in low:
            print(f"  - {k}: {msg}")
    if not issues:
        print("\n通过：无违禁词、无 7 位以上连续数字、图片无附加元数据。")

    print("\nJSON:", json.dumps({"md": res_md, "images": res_img}, ensure_ascii=False))
    sys.exit(1 if high else 0)


if __name__ == "__main__":
    main()
