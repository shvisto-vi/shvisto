#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Render 3:4 小红书信息卡 pages from JSON into PNG/JPG.

Usage:
    python render_cards.py cards.json --out /workspace [--jpg]

cards.json schema: see references/design-system.md and assets/example_cards.json
Requires: playwright + Chromium (falls back to /usr/bin/chromium).
"""
import argparse
import asyncio
import json
import os
import re
import sys
import tempfile
from pathlib import Path

CSS = """
* { margin:0; padding:0; box-sizing:border-box; }
html { width:__OUT_W__px; height:__OUT_H__px; overflow:hidden; background:#F2F6FB; }
body { width:__BASE_W__px; height:__BASE_H__px; overflow:hidden; transform:scale(__SCALE__); transform-origin:top left;
  font-family:'Noto Sans CJK SC','Noto Sans SC',sans-serif; background:#F2F6FB; color:#14273D; position:relative; }
.page { width:100%; height:100%; padding:84px 78px 70px; position:relative; overflow:hidden; }

.deco-tr { position:absolute; width:420px; height:420px; border-radius:50%; right:-170px; top:-170px;
  background:radial-gradient(circle at 35% 35%, #E6F1FE 0%, #BCD8FA 100%); opacity:1; }
.deco-bl { position:absolute; width:280px; height:280px; border-radius:50%; left:-140px; bottom:-120px;
  background:#1C4E80; opacity:.08; }
.grid-dots { position:absolute; right:78px; bottom:70px; width:170px; height:130px;
  background-image:radial-gradient(#1C4E80 2.6px, transparent 2.6px); background-size:26px 26px; opacity:.22; }

.top { display:flex; align-items:center; gap:18px; position:relative; z-index:2; }
.kicker { font-size:30px; font-weight:900; letter-spacing:3px; color:#1C4E80; }
.kicker-line { height:4px; width:64px; background:#EE5A34; border-radius:2px; }
.kicker-note { font-size:26px; color:#73879D; font-weight:500; letter-spacing:1px; }

.badge { display:inline-flex; align-items:center; gap:10px; background:#1C4E80; color:#F2F6FB;
  font-size:26px; font-weight:700; padding:10px 24px; border-radius:999px; letter-spacing:1px; }

h2.title { font-size:76px; line-height:1.22; font-weight:900; letter-spacing:1px; margin-top:26px; position:relative; z-index:2; }
.hl { background:linear-gradient(transparent 62%, #FFCE4F 62%, #FFCE4F 94%, transparent 94%); padding:0 4px; }
.tc-green { color:#1C4E80; }
.tc-red { color:#C9431F; }

.footer { position:absolute; left:78px; right:78px; bottom:52px; display:flex; justify-content:space-between;
  align-items:center; font-size:23px; color:#8092A6; letter-spacing:1px; z-index:3; gap:12px; }
.pageno { font-family:'Noto Serif CJK SC',serif; font-size:28px; color:#1C4E80; font-weight:700; }
.brand { display:inline-flex; align-items:center; gap:10px; }
.brand .logo { background:#1C4E80; color:#FFFFFF; font-size:18px; font-weight:900; letter-spacing:1.5px;
  padding:5px 10px 4px; border-radius:7px; }
.brand .name { font-size:23px; font-weight:900; color:#1C4E80; letter-spacing:1.5px; }
.brand-top .logo { font-size:21px; padding:7px 12px 6px; border-radius:999px; }
.brand-top .name { font-size:28px; }
.brand-top { background:#FFFFFF; border:3px solid #14273D; border-radius:999px; padding:8px 20px 8px 10px;
  box-shadow:5px 6px 0 #14273D; }
.wm { position:absolute; right:78px; top:96px; z-index:3; opacity:.95; }

/* cover */
.cover .big { margin-top:56px; position:relative; z-index:2; }
.cover h1 { font-size:168px; line-height:1.06; font-weight:900; letter-spacing:2px; }
.cover h1 .l2 { color:#1C4E80; }
.cover h1 .l3 { display:inline-block; background:#EE5A34; color:#FFFFFF; padding:0 26px 14px; border-radius:18px;
  transform:rotate(-1.6deg); margin-left:-6px; }
.dateline { margin-top:62px; display:flex; align-items:stretch; gap:0; background:#1C4E80; color:#FFFFFF;
  border-radius:26px; padding:36px 44px; position:relative; z-index:2; box-shadow:12px 14px 0 #D5E3F4; }
.dateline .lab { font-size:30px; letter-spacing:4px; font-weight:700; opacity:.85; writing-mode:vertical-rl; margin-right:34px; }
.dateline .num { font-size:92px; font-weight:900; line-height:1; letter-spacing:2px; }
.dateline .num small { font-size:40px; font-weight:700; margin:0 12px; opacity:.8; }
.dateline .tip { margin-left:auto; align-self:flex-end; font-size:27px; line-height:1.5; opacity:.9; text-align:right; }
.points { margin-top:52px; display:grid; grid-template-columns:1fr 1fr; gap:22px; position:relative; z-index:2; }
.point { background:#FFFFFF; border:3px solid #14273D; border-radius:20px; padding:24px 30px;
  font-size:34px; font-weight:800; display:flex; align-items:center; gap:18px; box-shadow:7px 8px 0 #14273D; }
.point i { font-style:normal; font-size:27px; font-weight:900; color:#FFFFFF; background:#EE5A34;
  width:48px; height:48px; border-radius:50%; display:flex; align-items:center; justify-content:center; flex:none; }

/* generic cards */
.card { background:#FFFFFF; border-radius:26px; padding:38px 42px; position:relative; z-index:2;
  border:2px solid #DEE8F3; box-shadow:0 10px 0 rgba(20,39,61,.06); }
.card + .card { margin-top:26px; }
.card-tag { display:inline-block; font-size:27px; font-weight:900; letter-spacing:2px; padding:8px 20px;
  border-radius:10px; background:#1C4E80; color:#FFFFFF; margin-bottom:20px; }
.card-tag.o { background:#EE5A34; }
.card-tag.y { background:#FFC94D; color:#14273D; }
.card ul { list-style:none; margin-top:8px; }
.card li { font-size:31px; line-height:1.6; padding-left:42px; position:relative; color:#425268; margin-top:14px; }
.card li::before { content:''; position:absolute; left:6px; top:19px; width:16px; height:16px; border-radius:4px;
  background:#1C4E80; transform:rotate(45deg); }
.card li.o::before { background:#EE5A34; }
.card .em { color:#C9431F; font-weight:900; }

/* numbered steps (list page) */
.steps { margin-top:30px; position:relative; z-index:2; }
.step { display:flex; gap:26px; background:#FFFFFF; border-radius:22px; padding:30px 34px; margin-bottom:20px;
  border:2px solid #DEE8F3; }
.step .n { font-family:'Noto Serif CJK SC',serif; font-size:54px; font-weight:900; color:#EE5A34; line-height:1; width:64px; flex:none; padding-top:2px; }
.step .c h4 { font-size:37px; font-weight:900; margin-bottom:8px; }
.step .c p { font-size:29px; line-height:1.55; color:#4A5B70; }

/* rules page */
.redlines .card { border-color:#FFD9CB; }
.rl { display:flex; gap:22px; align-items:flex-start; padding:22px 0; border-bottom:2px dashed #D7E3F1; }
.rl:last-child { border-bottom:none; padding-bottom:0; }
.rl .x { flex:none; width:52px; height:52px; border-radius:14px; background:#EE5A34; color:#fff;
  font-size:32px; font-weight:900; display:flex; align-items:center; justify-content:center; margin-top:2px; }
.rl .t { font-size:34px; line-height:1.5; font-weight:700; }
.rl .t .strong { color:#C9431F; }
.rl .t small { display:block; font-size:27px; font-weight:500; color:#71849A; margin-top:4px; }

/* timeline */
.tl { position:relative; margin-top:40px; padding-left:10px; z-index:2; }
.tl-item { display:flex; gap:30px; position:relative; padding-bottom:64px; }
.tl-item:last-child { padding-bottom:0; }
.tl-item::before { content:''; position:absolute; left:23px; top:52px; bottom:0; width:4px; background:#C9D8EA; }
.tl-item:last-child::before { display:none; }
.tl-dot { width:50px; height:50px; border-radius:50%; background:#FFFFFF; border:7px solid #1C4E80; flex:none; z-index:1; }
.tl-dot.red { border-color:#EE5A34; background:#EE5A34; }
.tl-body h4 { font-size:40px; font-weight:900; margin-bottom:8px; }
.tl-body p { font-size:30px; color:#4A5B70; line-height:1.55; }
.tl-date { font-size:26px; font-weight:800; color:#EE5A34; letter-spacing:2px; }

/* materials */
.mat { display:flex; flex-direction:column; gap:18px; margin-top:26px; position:relative; z-index:2; }
.mat-row { background:#FFFFFF; border-radius:20px; border:2px solid #DEE8F3; padding:26px 32px; display:flex; gap:24px; align-items:flex-start; }
.mat-row .idx { font-family:'Noto Serif CJK SC',serif; font-size:40px; font-weight:900; color:#1C4E80; width:52px; flex:none; }
.mat-row .m h4 { font-size:34px; font-weight:900; margin-bottom:8px; }
.mat-row .m p { font-size:28px; line-height:1.55; color:#4A5B70; }

.warn { margin-top:30px; background:#FFF1EA; border-radius:20px; padding:28px 34px; position:relative; z-index:2;
  border:2px solid #FFD7C8; font-size:30px; line-height:1.58; color:#8A3418; }
.warn b { color:#C9431F; }
.endnote { margin-top:34px; position:relative; z-index:2; font-size:28px; color:#71849A; line-height:1.6; }
"""


def style_title(parts, cover=False):
    """parts: [[text, style], ...]; "\n" inside text is a line break; parts are concatenated."""
    out = []
    for text, style in parts:
        text = text.replace("\n", "<br>")
        if cover:
            cls = {"green": "l2", "red": "l3"}.get(style, "")
        else:
            cls = {"hl": "hl", "green": "tc-green", "red": "tc-red"}.get(style, "")
        out.append(f'<span class="{cls}">{text}</span>' if cls else text)
    return "".join(out)


def top_line(kicker="", note="", right_extra=""):
    if not kicker and not note:
        return ""
    line = '<div class="top">'
    if kicker:
        line += f'<span class="kicker">{kicker}</span><span class="kicker-line"></span>'
    if note:
        line += f'<span class="kicker-note">{note}</span>'
    line += right_extra
    return line + "</div>"


def brand(meta, top=False):
    logo = meta.get("brand_logo", "")
    name = meta.get("brand_name", "")
    if not logo and not name:
        return ""
    cls = "brand brand-top" if top else "brand"
    h = f'<span class="{cls}">'
    if logo:
        h += f'<span class="logo">{logo}</span>'
    if name:
        h += f'<span class="name">{name}</span>'
    return h + "</span>"


def footer(meta, no, total):
    left = brand(meta) or ""
    return (
        '<div class="footer">'
        f'<span>{left}</span>'
        f'<span>{meta.get("source", "")}</span>'
        f'<span class="pageno">{no:02d}/{total:02d}</span></div>'
    )


def warn_block(text):
    return f'<div class="warn">{text}</div>' if text else ""


def build_cover(pg, meta):
    t = pg["title"]
    rows = [style_title([part], cover=True) for part in t]
    rows = [r.replace("\n", "<br>") for r in rows]
    d = pg.get("date", {})
    top_right = f'<span style="margin-left:auto;">{brand(meta, top=True)}</span>' if (meta.get("brand_logo") or meta.get("brand_name")) else ""
    points = "".join(f'<div class="point"><i>{i+1}</i>{p}</div>' for i, p in enumerate(pg.get("points", [])))
    return f"""
<div class="page cover">
  <div class="deco-tr"></div><div class="deco-bl"></div>
  <div class="top">
    <span class="badge">{pg.get("badge","")}</span>
    <span class="kicker-note">{pg.get("kicker","")}</span>
    {top_right}
  </div>
  <div class="big"><h1>{"".join(rows)}</h1></div>
  <div class="dateline">
    <div class="lab">{d.get("label","")}</div>
    <div class="num">{d.get("main","")}<small>{d.get("sep","—")}</small>{d.get("end","")}</div>
    <div class="tip">{d.get("tip","")}</div>
  </div>
  <div class="points">{points}</div>
  {footer(meta, pg["_no"], pg["_total"])}
</div>"""


def build_list(pg, meta):
    items = "".join(
        f'<div class="step"><div class="n">{it.get("n","")}</div><div class="c">'
        f'<h4>{it.get("head","")}</h4><p>{it.get("body","")}</p></div></div>'
        for it in pg.get("items", [])
    )
    return f"""
<div class="page">
  <div class="deco-bl"></div>
  <div class="wm">{brand(meta)}</div>
  {top_line(pg.get("kicker",""), pg.get("note",""))}
  <h2 class="title">{style_title(pg["title"])}</h2>
  <div class="steps">{items}</div>
  {warn_block(pg.get("warn",""))}
  {footer(meta, pg["_no"], pg["_total"])}
</div>"""


def build_cards(pg, meta):
    cards = []
    for c in pg.get("cards", []):
        tag = c.get("tag", "")
        ts = c.get("tag_style", "")
        tc = {"": "", "o": " o", "y": " y"}.get(ts, "")
        lis = "".join(f'<li>{b}</li>' for b in c.get("bullets", []))
        cards.append(f'<div class="card"><span class="card-tag{tc}">{tag}</span><ul>{lis}</ul></div>')
    return f"""
<div class="page">
  <div class="deco-bl"></div>
  <div class="wm">{brand(meta)}</div>
  {top_line(pg.get("kicker",""), pg.get("note",""))}
  <h2 class="title">{style_title(pg["title"])}</h2>
  <div style="margin-top:34px;">{"".join(cards)}</div>
  {warn_block(pg.get("warn",""))}
  {footer(meta, pg["_no"], pg["_total"])}
</div>"""


def build_materials(pg, meta):
    rows = "".join(
        f'<div class="mat-row"><div class="idx">{r.get("idx","")}</div><div class="m">'
        f'<h4>{r.get("head","")}</h4><p>{r.get("body","")}</p></div></div>'
        for r in pg.get("rows", [])
    )
    return f"""
<div class="page">
  <div class="deco-bl"></div>
  <div class="wm">{brand(meta)}</div>
  {top_line(pg.get("kicker",""), pg.get("note",""))}
  <h2 class="title">{style_title(pg["title"])}</h2>
  <div class="mat">{rows}</div>
  {"<div class='endnote'>" + pg["endnote"] + "</div>" if pg.get("endnote") else ""}
  {footer(meta, pg["_no"], pg["_total"])}
</div>"""


def build_rules(pg, meta):
    rules = "".join(
        f'<div class="rl"><div class="x">{r.get("n","")}</div>'
        f'<div class="t">{r.get("text","")}<span class="strong">{r.get("strong","")}</span>'
        f'<small>{r.get("sub","")}</small></div></div>'
        for r in pg.get("rules", [])
    )
    return f"""
<div class="page redlines">
  <div class="deco-bl"></div>
  <div class="wm">{brand(meta)}</div>
  {top_line(pg.get("kicker",""), pg.get("note",""))}
  <h2 class="title">{style_title(pg["title"])}</h2>
  <div class="card" style="margin-top:34px;">{rules}</div>
  {warn_block(pg.get("warn",""))}
  {footer(meta, pg["_no"], pg["_total"])}
</div>"""


def build_timeline(pg, meta):
    items = ""
    for it in pg.get("items", []):
        cls = "tl-dot red" if it.get("red") else "tl-dot"
        date = f'<div class="tl-date">{it["date"]}</div>' if it.get("date") else ""
        items += (
            f'<div class="tl-item"><div class="{cls}"></div><div class="tl-body">'
            f'{date}<h4>{it.get("head","")}</h4><p>{it.get("body","")}</p></div></div>'
        )
    return f"""
<div class="page">
  <div class="deco-bl"></div>
  <div class="grid-dots"></div>
  <div class="wm">{brand(meta)}</div>
  {top_line(pg.get("kicker",""), pg.get("note",""))}
  <h2 class="title">{style_title(pg["title"])}</h2>
  <div class="tl">{items}</div>
  {warn_block(pg.get("warn",""))}
  {footer(meta, pg["_no"], pg["_total"])}
</div>"""


BUILDERS = {
    "cover": build_cover,
    "list": build_list,
    "cards": build_cards,
    "materials": build_materials,
    "rules": build_rules,
    "timeline": build_timeline,
}


def render_html(doc, page_no=None, total_pages=None):
    meta = doc["meta"]
    out_w = int(meta.get("width", 1242))
    out_h = int(meta.get("height", 1660))
    base_w = 1080
    scale = out_w / base_w
    base_h = out_h / scale
    css = (
        CSS.replace("__OUT_W__", str(out_w))
        .replace("__OUT_H__", str(out_h))
        .replace("__BASE_W__", str(base_w))
        .replace("__BASE_H__", f"{base_h:.2f}")
        .replace("__SCALE__", f"{scale:.6f}")
    )
    pages = doc["pages"]
    total = total_pages or len(pages)
    for i, pg in enumerate(pages, 1):
        pg["_no"] = page_no or i
        pg["_total"] = total
    body = "".join(BUILDERS[pg["type"]](pg, meta) for pg in pages)
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}</style></head><body>{body}</body></html>""", out_w, out_h


async def shoot(html, out_png, out_w, out_h):
    from playwright.async_api import async_playwright

    async with async_playwright() as p:
        try:
            browser = await p.chromium.launch(args=["--no-sandbox", "--font-render-hinting=none"])
        except Exception:
            browser = await p.chromium.launch(
                executable_path="/usr/bin/chromium",
                args=["--no-sandbox", "--font-render-hinting=none"],
            )
        page = await browser.new_page(viewport={"width": out_w, "height": out_h}, device_scale_factor=1)
        await page.set_content(html, wait_until="load")
        await page.wait_for_timeout(300)
        await page.screenshot(path=out_png, type="png")
        await browser.close()


def to_jpg(png_path, quality=95):
    from PIL import Image

    jpg = str(png_path)[:-4] + ".jpg"
    Image.open(png_path).convert("RGB").save(jpg, "JPEG", quality=quality, subsampling=0, optimize=True)
    return jpg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("json_path")
    ap.add_argument("--out", default="/workspace")
    ap.add_argument("--jpg", action="store_true", help="also export JPG (no EXIF)")
    args = ap.parse_args()

    doc = json.loads(Path(args.json_path).read_text(encoding="utf-8"))
    meta = doc["meta"]
    prefix = meta.get("prefix", "cards")
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    pages_html = []
    # render page-by-page to keep HTML files small for inspection
    total = len(doc["pages"])
    for i, pg in enumerate(doc["pages"], 1):
        one = {"meta": meta, "pages": [dict(pg)]}
        # rewrite footer numbering in single-page render
        html, ow, oh = render_html(one, page_no=i, total_pages=total)
        slug = pg.get("slug") or pg["type"]
        name = f"{prefix}_{i:02d}_{slug}"
        tmp_dir = tempfile.mkdtemp(prefix="xhs_cards_")
        html_path = os.path.join(tmp_dir, name + ".html")
        Path(html_path).write_text(html, encoding="utf-8")
        out_png = str(out_dir / (name + ".png"))
        asyncio.run(shoot(html, out_png, ow, oh))
        files = [out_png]
        if args.jpg:
            files.append(to_jpg(out_png))
        print("wrote:", ", ".join(files))
        pages_html.append(html_path)


if __name__ == "__main__":
    main()
