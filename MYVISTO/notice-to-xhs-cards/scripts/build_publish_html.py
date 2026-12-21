#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build a standalone one-click publish page (HTML) from the copy markdown + cards.

Usage:
    python build_publish_html.py --md /workspace/xxx_小红书文案.md \
        --images /workspace --prefix xxx_ \
        --meta "2027 寒假 · 上海虹口 · 中学生转学" \
        --source "虹口区教育局公告 · 2026.12.18" \
        [--out /workspace/xxx_一键发布.html]

The HTML embeds all PNG cards as base64, provides copy-title / copy-body+tags /
copy-tags / copy-image buttons, and a lightbox. No external assets.
"""
import argparse
import base64
import glob
import html
import json
import re
import sys
from pathlib import Path

TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<meta name="theme-color" content="#1C4E80">
<meta name="description" content="__TITLE__">
<title>__TITLE__｜小红书发布页</title>
<style>
:root{
  --paper:#F2F6FB; --card:#FFFFFF; --ink:#14273D; --green:#1C4E80; --green-deep:#143B66;
  --red:#EE5A34; --sun:#FFCE4F; --line:#D3DFEE; --muted:#73879D; --cream:#FFFFFF;
  --sans:"PingFang SC","Hiragino Sans GB","Noto Sans CJK SC","Noto Sans SC","Microsoft YaHei",sans-serif;
  --serif:"Songti SC","STSong","Noto Serif CJK SC","Source Han Serif SC","SimSun",serif;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{
  margin:0; color:var(--ink); font-family:var(--sans); background-color:var(--paper);
  background-image:radial-gradient(rgba(29,36,32,.075) 1px, transparent 1px);
  background-size:24px 24px; -webkit-font-smoothing:antialiased; text-rendering:optimizeLegibility;
}
button{font:inherit; color:inherit; cursor:pointer}
a{color:inherit}
::selection{background:var(--sun); color:var(--ink)}
.shell{max-width:1400px; margin:0 auto; padding-inline:clamp(18px,3.2vw,48px)}
.skip{position:absolute; left:-9999px; top:8px; background:var(--sun); color:var(--ink); padding:8px 14px; border:2px solid var(--ink); border-radius:8px; z-index:99}
.skip:focus{left:12px}

/* masthead */
.masthead{border-bottom:2px solid var(--ink); background:rgba(244,238,221,.86); backdrop-filter:blur(6px)}
.masthead-in{display:flex; align-items:center; gap:18px; min-height:64px}
.brand{display:inline-flex; align-items:center; gap:9px; text-decoration:none; font-weight:900; color:var(--green); letter-spacing:1.5px; font-size:18px; white-space:nowrap}
.brand-mark{background:var(--green); color:var(--cream); font-size:12px; font-weight:900; letter-spacing:1.6px; padding:5px 8px 4px; border-radius:6px}
.mast-center{margin-left:auto; font-size:13px; font-weight:700; letter-spacing:2px; color:var(--muted); white-space:nowrap}
.mast-center i{font-style:normal; color:var(--red); padding:0 4px}
.mast-right{font-size:13px; color:var(--muted); white-space:nowrap}

/* hero */
.hero{background:var(--green); color:var(--cream); border-bottom:2px solid var(--ink); position:relative; overflow:hidden}
.hero::before{content:""; position:absolute; right:-150px; top:-210px; width:520px; height:520px; border-radius:50%; border:96px solid rgba(247,201,72,.14); pointer-events:none}
.hero::after{content:""; position:absolute; left:-80px; bottom:-160px; width:300px; height:300px; border-radius:50%; background:rgba(251,246,233,.055); pointer-events:none}
.hero-in{position:relative; z-index:1; display:grid; grid-template-columns:minmax(0,1fr) 330px; gap:clamp(30px,5vw,68px); align-items:center; padding-block:clamp(34px,5vw,62px)}
.hero-meta{display:flex; align-items:center; gap:12px; margin:0 0 20px; color:var(--sun); font-size:14px; font-weight:800; letter-spacing:2px}
.hero-meta::before{content:""; width:34px; height:3px; background:var(--sun); border-radius:2px}
.hero h1{font-family:var(--serif); font-weight:900; font-size:clamp(46px,6.6vw,100px); line-height:1.07; margin:0; letter-spacing:.01em}
.h1-line{display:block}
.hl-red{display:inline-block; background:var(--red); color:#FFFFFF; border-radius:.12em; padding:0 .14em .05em; transform:rotate(-1.4deg); margin-top:.05em}
.hero-sub{max-width:42em; margin:24px 0 0; font-size:clamp(14px,1.3vw,16px); line-height:1.9; color:rgba(251,246,233,.86)}

/* ticket */
.ticket{background:var(--card); color:var(--ink); border:2px solid var(--ink); border-radius:22px; padding:22px 22px 20px; box-shadow:10px 10px 0 rgba(10,24,20,.4); transform:rotate(.7deg)}
.ticket-top{display:flex; justify-content:space-between; align-items:center; gap:10px; padding-bottom:12px; border-bottom:2px dashed var(--line); font-size:12px; font-weight:800; letter-spacing:1.6px; color:var(--muted)}
.ticket-top b{color:var(--green)}
.stats{display:grid; grid-template-columns:1fr 1fr; margin:0 0 16px}
.stat{padding:14px 4px 12px}
.stat:nth-child(odd){border-right:1px dashed var(--line)}
.stat:nth-child(-n+2){border-bottom:1px dashed var(--line)}
.stat dt{font-size:12px; font-weight:700; color:var(--muted); letter-spacing:1px}
.stat dd{margin:3px 0 0; font-size:31px; font-weight:900; line-height:1.15; font-variant-numeric:tabular-nums}
.stat dd small{font-size:12px; font-weight:700; color:var(--muted); margin-left:4px; letter-spacing:0}
.ticket-actions{display:grid; gap:10px}

/* buttons */
.btn{display:inline-flex; align-items:center; justify-content:center; gap:8px; min-height:46px; padding:0 18px; border:2px solid var(--ink); border-radius:10px; background:var(--card); color:var(--ink); font-size:15px; font-weight:800; letter-spacing:.3px; box-shadow:3px 3px 0 var(--ink); transition:transform .12s ease, box-shadow .12s ease, background-color .12s ease; text-decoration:none; user-select:none}
.btn:hover{transform:translate(-1px,-1px); box-shadow:4px 4px 0 var(--ink)}
.btn:active{transform:translate(2px,2px); box-shadow:0 0 0 var(--ink)}
.btn-sun{background:var(--sun)}
.btn-sun:hover{background:#FFD666}
.btn-block{width:100%}
.btn-done{background:var(--green); color:var(--cream)}
button:focus-visible, a:focus-visible{outline:3px solid var(--sun); outline-offset:3px}
.ticket button:focus-visible{outline-color:var(--red)}

/* workspace */
.workspace{display:grid; grid-template-columns:minmax(0,1fr) 420px; gap:clamp(22px,2.6vw,36px); align-items:start; padding-block:40px 58px}
.section-head{display:flex; align-items:flex-end; justify-content:space-between; gap:16px; flex-wrap:wrap; margin-bottom:18px; padding-bottom:12px; border-bottom:2px solid var(--ink)}
.section-head h2{margin:0; font-family:var(--serif); font-weight:900; font-size:clamp(27px,2.6vw,36px); line-height:1.2; letter-spacing:.5px}
.section-head h2 span{font-family:var(--sans); font-size:13px; font-weight:700; color:var(--muted); letter-spacing:.6px; margin-left:12px; white-space:nowrap}
.hint{margin:0; font-size:12.5px; color:var(--muted); line-height:1.6}

/* plates */
.plate-grid{list-style:none; margin:0; padding:0; display:grid; grid-template-columns:repeat(auto-fill,minmax(200px,1fr)); gap:24px 20px}
.plate{position:relative}
.plate-open{display:block; width:100%; padding:0; border:2px solid var(--ink); border-radius:14px; overflow:hidden; background:var(--card); box-shadow:6px 6px 0 #D3DFEE; transition:transform .16s ease, box-shadow .16s ease}
.plate-open:hover{transform:translateY(-3px); box-shadow:8px 9px 0 #D3DFEE}
.plate-open img{display:block; width:100%; aspect-ratio:3/4; object-fit:cover}
.plate-label{display:flex; align-items:center; gap:8px; padding:8px 12px; border-top:2px solid var(--ink); background:var(--card); text-align:left}
.plate-no{font-family:var(--serif); font-size:17px; font-weight:900; color:var(--red); font-variant-numeric:tabular-nums}
.plate-name{font-size:13.5px; font-weight:800; letter-spacing:.5px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis}
.save-img{position:absolute; right:10px; bottom:52px; padding:5px 11px; border:1.5px solid var(--ink); border-radius:999px; background:rgba(255,253,247,.95); font-size:12px; font-weight:800; box-shadow:2px 2px 0 var(--ink); opacity:0; transform:translateY(3px); transition:opacity .15s ease, transform .15s ease}
.plate:hover .save-img, .save-img:focus-visible{opacity:1; transform:none}
@media (hover:none){.save-img{opacity:1; transform:none}}

/* deck */
.deck{background:var(--card); border:2px solid var(--ink); border-radius:20px; padding:22px 24px 20px; box-shadow:8px 8px 0 #D3DFEE}
.deck-head{display:flex; align-items:center; justify-content:space-between; gap:12px; padding-bottom:14px; border-bottom:2px solid var(--ink)}
.deck-head h2{margin:0; font-family:var(--serif); font-weight:900; font-size:30px; letter-spacing:.5px}
.stamp{display:inline-block; font-size:12px; font-weight:900; letter-spacing:2px; color:var(--red); border:2px solid var(--red); border-radius:6px; padding:4px 8px 3px; transform:rotate(4deg); opacity:.9; white-space:nowrap}
.field{padding:16px 0 15px; border-bottom:1px dashed var(--line)}
.field-head{display:flex; align-items:center; gap:9px; margin-bottom:10px}
.field-head label{font-size:12px; font-weight:900; letter-spacing:2px; color:var(--green)}
.count{font-size:12px; color:var(--muted); font-weight:600; margin-right:auto; white-space:nowrap}
.copy-btn{min-height:34px; padding:0 12px; border:1.5px solid var(--ink); border-radius:8px; background:var(--card); font-size:13px; font-weight:800; box-shadow:2px 2px 0 var(--ink); transition:transform .1s ease, box-shadow .1s ease, background-color .1s ease; white-space:nowrap}
.copy-btn:hover{transform:translate(-1px,-1px); box-shadow:3px 3px 0 var(--ink)}
.copy-btn:active{transform:translate(2px,2px); box-shadow:0 0 0 var(--ink)}
.copy-btn.solid{background:var(--green); color:var(--cream)}
.copy-btn.done{background:var(--sun); color:var(--ink)}
.titles{list-style:none; margin:0; padding:0; display:grid; gap:10px}
.title-opt{display:grid; grid-template-columns:auto minmax(0,1fr) auto; align-items:center; gap:10px; padding:11px 12px; border:1.5px solid var(--line); border-radius:12px; background:#fff}
.title-opt:first-child{border-color:var(--green); background:#F5F9FF}
.t-no{font-family:var(--serif); font-size:15px; font-weight:900; color:var(--red); font-variant-numeric:tabular-nums; align-self:start; padding-top:4px}
.t-text{margin:0; font-family:var(--serif); font-size:19px; font-weight:900; line-height:1.45; letter-spacing:.2px; word-break:keep-all; overflow-wrap:anywhere}
.t-meta{margin:4px 0 0; font-size:11.5px; font-weight:700; color:var(--muted)}
.title-opt .copy-btn{min-height:32px; padding:0 10px; font-size:12.5px}
.body-scroll{max-height:272px; overflow:auto; padding-right:8px; scrollbar-width:thin; scrollbar-color:var(--line) transparent}
.body-scroll.expanded{max-height:none}
.body-scroll p{margin:0 0 12px; font-size:15px; line-height:1.9; white-space:pre-wrap}
.body-scroll p:last-child{margin-bottom:0}
.more-btn{display:inline-block; margin:8px 0 0; padding:0; border:0; background:none; color:var(--green); font-size:13px; font-weight:800; text-decoration:underline; text-underline-offset:3px}
.field-note{margin:8px 0 0; font-size:12px; color:var(--muted); line-height:1.6}
.tags{display:flex; flex-wrap:wrap; gap:8px}
.tag{display:inline-flex; align-items:center; padding:5px 11px; border:1.5px solid var(--line); border-radius:999px; background:#EDF4FC; color:var(--green); font-size:13px; font-weight:800; white-space:nowrap}
.order{margin-top:16px; padding:14px 16px; border:1.5px dashed var(--line); border-radius:12px; background:#EDF4FC}
.order-title{margin:0 0 8px; font-size:12px; font-weight:900; letter-spacing:2px; color:var(--red)}
.order ol{list-style:none; counter-reset:s; margin:0; padding:0; display:grid; gap:6px}
.order li{counter-increment:s; display:flex; gap:9px; align-items:flex-start; font-size:12.5px; line-height:1.65; color:#4A5B70}
.order li::before{content:counter(s); flex:none; width:18px; height:18px; margin-top:1px; border-radius:50%; background:var(--green); color:var(--cream); font-size:11px; font-weight:800; display:flex; align-items:center; justify-content:center}
.source{margin:13px 0 0; font-size:11.5px; line-height:1.7; color:var(--muted)}

/* footer */
.colophon{border-top:2px solid var(--ink); background:rgba(255,253,247,.5)}
.colophon-in{display:flex; justify-content:space-between; gap:14px; padding-block:18px; font-size:12px; color:var(--muted); flex-wrap:wrap}
.colophon b{color:var(--green); letter-spacing:1px}

/* lightbox */
.lightbox{position:fixed; inset:0; z-index:70; display:none; align-items:center; justify-content:center; padding:20px; background:rgba(11,19,16,.92)}
.lightbox.open{display:flex}
.lb-stage{display:flex; flex-direction:column; gap:12px; align-items:center; max-width:min(94vw,700px)}
.lb-img{display:block; max-width:100%; max-height:calc(100vh - 150px); width:auto; border-radius:12px; border:2px solid #FFFFFF; box-shadow:0 20px 52px rgba(0,0,0,.55); background:#fff}
.lb-bar{width:100%; display:flex; align-items:center; justify-content:space-between; gap:12px; background:var(--card); border:2px solid var(--ink); border-radius:14px; padding:8px 10px 8px 16px}
.lb-name{font-size:14px; font-weight:900; white-space:nowrap; overflow:hidden; text-overflow:ellipsis}
.lb-name span{color:var(--red); font-family:var(--serif); margin-right:7px}
.lb-actions{display:flex; gap:8px; flex:none}
.lb-actions .btn{min-height:36px; padding:0 13px; font-size:13px; box-shadow:2px 2px 0 var(--ink)}
.lb-close{position:fixed; top:16px; right:16px; width:44px; height:44px; border-radius:50%; border:2px solid rgba(255,247,230,.7); background:rgba(255,247,230,.08); color:#FFFFFF; font-size:24px; line-height:1}
.lb-close:hover{background:rgba(255,247,230,.18)}
.lb-arrow{position:fixed; top:50%; transform:translateY(-50%); width:46px; height:46px; border-radius:50%; border:1.5px solid rgba(255,247,230,.5); background:rgba(255,247,230,.1); color:#FFFFFF; font-size:23px; line-height:1; display:none}
.lb-arrow:hover{background:rgba(255,247,230,.2)}
.lb-arrow.prev{left:14px}
.lb-arrow.next{right:14px}
.lb-arrow.show{display:flex; align-items:center; justify-content:center}

/* toast */
.toast{position:fixed; left:50%; bottom:26px; z-index:90; transform:translate(-50%,14px); opacity:0; pointer-events:none; transition:opacity .2s ease, transform .2s ease; background:var(--ink); color:#FFFFFF; font-size:14px; font-weight:700; line-height:1.5; padding:11px 20px; border-radius:999px; max-width:calc(100vw - 28px); text-align:center; box-shadow:0 10px 28px rgba(0,0,0,.3)}
.toast.show{opacity:1; transform:translate(-50%,0)}

@media (max-width:1024px){
  .hero-in{grid-template-columns:1fr; gap:32px}
  .ticket{max-width:380px; transform:none}
  .workspace{grid-template-columns:1fr}
  .deck{order:1}
  .plates{order:2}
  .mast-center{display:none}
  .mast-right{margin-left:auto}
}
@media (max-width:640px){
  .masthead-in{min-height:56px}
  .brand{font-size:16px}
  .mast-right{display:none}
  .hero-meta{font-size:12.5px; letter-spacing:1.4px; margin-bottom:16px}
  .hero-sub{margin-top:18px}
  .ticket{max-width:none}
  .workspace{padding-block:28px 40px}
  .section-head h2 span{display:block; margin:6px 0 0}
  .plate-grid{grid-template-columns:repeat(2,minmax(0,1fr)); gap:18px 14px}
  .plate-open{box-shadow:4px 4px 0 #D3DFEE}
  .save-img{opacity:1; transform:none}
  .deck{padding:18px 16px 16px; box-shadow:5px 5px 0 #D3DFEE}
  .body-scroll{max-height:236px}
  .t-text{font-size:17px}
  .lb-bar{padding-left:12px}
  .lb-actions .btn{padding:0 10px}
  .lb-arrow{display:none !important}
}
@media (prefers-reduced-motion:reduce){
  html{scroll-behavior:auto}
  *,*::before,*::after{transition:none !important; animation:none !important}
}
</style>
</head>
<body>
<a class="skip" href="#deck">跳到发布文案</a>
<header class="masthead">
  <div class="shell masthead-in">
    <span class="brand"><span class="brand-mark">VISTO</span>魔都教育说</span>
    <span class="mast-center">小红书发布页<i>·</i>图文校样</span>
    <span class="mast-right">__IMG_COUNT__ 张配图 · 3 个标题备选 · 文案一键复制</span>
  </div>
</header>

<section class="hero">
  <div class="shell hero-in">
    <div class="hero-copy">
      <p class="hero-meta">__META__</p>
      <h1>__HERO_TITLE__</h1>
      <p class="hero-sub">× 3 个标题备选、正文、话题和 __IMG_COUNT__ 张配图都在这一页。文案点按钮复制，配图点「保存图片」存到本机再上传。</p>
    </div>
    <aside class="ticket" aria-label="发布工单">
      <div class="ticket-top"><b>发布工单</b><span>可一键复制</span></div>
      <dl class="stats">
        <div class="stat"><dt>配图</dt><dd>__IMG_COUNT__<small>张</small></dd></div>
        <div class="stat"><dt>标题</dt><dd>__TITLE_LEN__<small>字</small></dd></div>
        <div class="stat"><dt>正文</dt><dd>__BODY_LEN__<small>字</small></dd></div>
        <div class="stat"><dt>话题</dt><dd>__TAG_COUNT__<small>个</small></dd></div>
      </dl>
      <div class="ticket-actions">
        <button class="btn btn-sun btn-block" type="button" data-copy="bodyTags">复制正文＋话题</button>
        <button class="btn btn-block" type="button" data-copy="title">复制主标题 ①</button>
      </div>
    </aside>
  </div>
</section>

<main class="shell workspace">
  <section class="plates" aria-labelledby="platesTitle">
    <div class="section-head">
      <h2 id="platesTitle">配图<span>__IMG_COUNT__ 张 · __SIZE__ · 按 01—__IMG_COUNT__ 顺序上传</span></h2>
      <p class="hint">单击看大图 · 「保存图片」存到本机后按顺序上传</p>
    </div>
    <ol class="plate-grid" id="plateGrid">
__PLATES__
    </ol>
  </section>

  <aside class="deck" id="deck" aria-label="发布文案">
    <div class="deck-head">
      <h2>发布稿</h2>
      <span class="stamp">可发布</span>
    </div>

    <div class="field">
      <div class="field-head">
        <label id="titleLabel">标题（3 选 1）</label>
        <span class="count">__TITLE_COUNT__ 个备选 · 均 ≤ 20 字</span>
      </div>
      <ol class="titles" aria-labelledby="titleLabel">__TITLES_HTML__</ol>
    </div>

    <div class="field">
      <div class="field-head">
        <label for="bodyText">正文</label>
        <span class="count">__BODY_LEN__ 字</span>
        <button class="copy-btn solid" type="button" data-copy="bodyTags">复制正文＋话题</button>
      </div>
      <div class="body-scroll" id="bodyScroll">
        <div id="bodyText">__BODY_HTML__</div>
      </div>
      <button class="more-btn" type="button" id="moreBtn" aria-expanded="false" aria-controls="bodyScroll">展开全文</button>
      <p class="field-note">话题已接在正文末尾，粘贴一次就齐。</p>
    </div>

    <div class="field">
      <div class="field-head">
        <label>话题</label>
        <span class="count">__TAG_COUNT__ 个</span>
        <button class="copy-btn" type="button" data-copy="tags">复制话题</button>
      </div>
      <div class="tags">__TAGS_HTML__</div>
    </div>

    <div class="order">
      <p class="order-title">发布顺序</p>
      <ol>
        <li>按 01—__IMG_COUNT__ 顺序上传配图，第 1 张做封面</li>
        <li>从 3 个标题里挑一个复制，贴进标题栏</li>
        <li>复制正文＋话题，贴进正文栏，发布</li>
      </ol>
    </div>
    <p class="source">来源：__SOURCE__ ｜ 政策以官网原文为准</p>
  </aside>
</main>

<footer class="colophon">
  <div class="shell colophon-in">
    <span><b>VISTO 魔都教育说</b> · 小红书图文发布页</span>
    <span>__SOURCE__ · 配图 __SIZE__</span>
  </div>
</footer>

<div class="lightbox" id="lightbox" role="dialog" aria-modal="true" aria-label="配图大图">
  <button class="lb-close" type="button" id="lbClose" aria-label="关闭">×</button>
  <button class="lb-arrow prev" type="button" id="lbPrev" aria-label="上一张">‹</button>
  <button class="lb-arrow next" type="button" id="lbNext" aria-label="下一张">›</button>
  <div class="lb-stage">
    <img class="lb-img" id="lbImg" alt="">
    <div class="lb-bar">
      <span class="lb-name" id="lbName"></span>
      <div class="lb-actions">
        <a class="btn btn-sun" id="lbSave" href="#" download>保存这张图</a>
      </div>
    </div>
  </div>
</div>

<div class="toast" id="toast" role="status" aria-live="polite"></div>

<script>
(function(){
  var COPY = __COPY_JSON__;
  var IMAGES = Array.prototype.map.call(document.querySelectorAll('#plateGrid .plate'), function(li){
    return {
      src: li.querySelector('img').getAttribute('src'),
      name: li.querySelector('.lb-label, .plate-name').textContent.trim(),
      no: li.querySelector('.plate-no').textContent.trim(),
      file: li.getAttribute('data-file')
    };
  });

  function toast(msg){
    var t = document.getElementById('toast');
    t.textContent = msg;
    t.classList.add('show');
    clearTimeout(toast._t);
    toast._t = setTimeout(function(){ t.classList.remove('show'); }, 2200);
  }

  function legacyCopy(text){
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly','');
    ta.style.position = 'fixed';
    ta.style.top = '0';
    ta.style.left = '-9999px';
    document.body.appendChild(ta);
    ta.select();
    ta.setSelectionRange(0, ta.value.length);
    var ok = false;
    try { ok = document.execCommand('copy'); } catch (e) {}
    ta.remove();
    return ok;
  }

  function flash(el, doneText){
    if(!el) return;
    if(!el.getAttribute('data-orig')) el.setAttribute('data-orig', el.textContent);
    el.textContent = doneText;
    el.classList.add('done');
    clearTimeout(el._t);
    el._t = setTimeout(function(){
      el.textContent = el.getAttribute('data-orig');
      el.classList.remove('done');
    }, 1600);
  }

  function copyText(text, okMsg, btn){
    function success(){
      toast(okMsg);
      if(btn) flash(btn, '已复制');
    }
    if(navigator.clipboard && window.isSecureContext){
      navigator.clipboard.writeText(text).then(success).catch(function(){
        if(legacyCopy(text)) success();
        else toast('复制失败，请手动选中文案复制');
      });
    } else {
      if(legacyCopy(text)) success();
      else toast('复制失败，请手动选中文案复制');
    }
  }

  document.addEventListener('click', function(e){
    var btn = e.target.closest('[data-copy]');
    if(!btn) return;
    var type = btn.getAttribute('data-copy');
    var map = {
      title: { text: COPY.titles[0], msg: '标题 ① 已复制' },
      body: { text: COPY.body, msg: '正文已复制' },
      tags: { text: COPY.tags, msg: '话题已复制' },
      bodyTags: { text: COPY.body + '\n\n' + COPY.tags, msg: '正文＋话题已复制' }
    };
    var tm = /^title-(\d+)$/.exec(type || '');
    var item = tm ? { text: COPY.titles[+tm[1] - 1], msg: '标题 ' + ['①','②','③'][+tm[1]-1] + ' 已复制' } : map[type];
    if(item) copyText(item.text, item.msg, btn);
  });

  /* expand / collapse body */
  var moreBtn = document.getElementById('moreBtn');
  var bodyScroll = document.getElementById('bodyScroll');
  moreBtn.addEventListener('click', function(){
    var open = bodyScroll.classList.toggle('expanded');
    moreBtn.textContent = open ? '收起正文' : '展开全文';
    moreBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
  });

  /* save image */
  function saveImage(img, btn){
    var a = document.createElement('a');
    a.href = img.src;
    a.download = img.file || ('card-' + img.no + '.png');
    document.body.appendChild(a);
    a.click();
    a.remove();
    toast('第 ' + img.no + ' 张已保存：' + (img.file || ('card-' + img.no + '.png')));
    if(btn) flash(btn, '已保存');
  }

  document.querySelectorAll('.save-img').forEach(function(btn){
    btn.addEventListener('click', function(e){
      e.stopPropagation();
      var idx = parseInt(btn.getAttribute('data-idx'), 10);
      saveImage(IMAGES[idx], btn);
    });
  });

  /* lightbox */
  var lb = document.getElementById('lightbox');
  var lbImg = document.getElementById('lbImg');
  var lbName = document.getElementById('lbName');
  var lbSave = document.getElementById('lbSave');
  var lbPrev = document.getElementById('lbPrev');
  var lbNext = document.getElementById('lbNext');
  var current = 0;

  function renderLb(){
    var it = IMAGES[current];
    lbImg.src = it.src;
    lbImg.alt = '配图 ' + it.no + ' ' + it.name;
    lbName.innerHTML = '<span>' + it.no + '</span>' + it.name;
    lbSave.href = it.src;
    lbSave.download = it.file || ('card-' + it.no + '.png');
    var many = IMAGES.length > 1;
    lbPrev.classList.toggle('show', many);
    lbNext.classList.toggle('show', many);
  }
  function openLb(idx){
    current = (idx + IMAGES.length) % IMAGES.length;
    renderLb();
    lb.classList.add('open');
    document.documentElement.style.overflow = 'hidden';
    document.getElementById('lbClose').focus();
  }
  function closeLb(){
    lb.classList.remove('open');
    document.documentElement.style.overflow = '';
  }
  document.querySelectorAll('.plate-open').forEach(function(btn){
    btn.addEventListener('click', function(){
      openLb(parseInt(btn.getAttribute('data-idx'), 10));
    });
  });
  document.getElementById('lbClose').addEventListener('click', closeLb);
  lbPrev.addEventListener('click', function(e){ e.stopPropagation(); current = (current - 1 + IMAGES.length) % IMAGES.length; renderLb(); });
  lbNext.addEventListener('click', function(e){ e.stopPropagation(); current = (current + 1) % IMAGES.length; renderLb(); });
  lb.addEventListener('click', function(e){ if(e.target === lb) closeLb(); });
  document.addEventListener('keydown', function(e){
    if(!lb.classList.contains('open')) return;
    if(e.key === 'Escape') closeLb();
    else if(e.key === 'ArrowLeft'){ current = (current - 1 + IMAGES.length) % IMAGES.length; renderLb(); }
    else if(e.key === 'ArrowRight'){ current = (current + 1) % IMAGES.length; renderLb(); }
  });
})();
</script>
</body>
</html>
"""


def esc(s):
    return html.escape(str(s), quote=True)


def parse_md(md_path):
    md = Path(md_path).read_text(encoding="utf-8")

    def clean_title(raw):
        t = raw.strip().lstrip("-*• ").strip()
        t = t.strip("*").strip()
        t = re.sub(r"\s*[（(][^）)]*[）)]\s*$", "", t).strip()
        return t.strip("*").strip()

    # 标题区：主标题 + 同节下的备选（最多取 3 个）
    m = re.search(r"^##\s*[^\n]*标题[^\n]*\n(.*?)(?=^##\s|\Z)", md, re.M | re.S)
    if not m:
        raise SystemExit("title section not found (need ## 一、标题 ...)")
    titles = []
    for line in m.group(1).splitlines():
        line = line.strip()
        if not line:
            continue
        if "主标题" in line:
            raw = re.split(r"[：:]", line, 1)[-1]
        elif re.match(r"^[-*•]\s+", line):
            raw = re.sub(r"^[-*•]\s+", "", line)
        else:
            continue
        t = clean_title(raw)
        if t and t not in titles:
            titles.append(t)
        if len(titles) == 3:
            break
    if not titles:
        raise SystemExit("title not found (need 主标题：... under ## 一、标题)")
    title = titles[0]

    m = re.search(r"^##\s*[^\n]*正文[^\n]*\n(.*?)(?=\n---\s*$|\n\*\*字数\*\*|\n##\s|\Z)", md, re.M | re.S)
    if not m:
        raise SystemExit("body section not found (need ## 二、正文 ...)")
    body = m.group(1).strip()
    body = re.sub(r"\n{3,}", "\n\n", body)

    m = re.search(r"^##\s*[^\n]*话题标签[^\n]*\n(.*?)(?=\n---\s*$|\n##\s|\Z)", md, re.M | re.S)
    if not m:
        raise SystemExit("tags section not found (need ## 三、话题标签 ...)")
    tags = re.findall(r"#[^\s#|]+", m.group(1))
    tags = [t.rstrip("，。、；;") for t in tags]

    return titles, body, tags


def build_hero_title(title):
    if "：" in title:
        a, b = title.split("：", 1)
        line1 = esc(a + "：")
    elif ":" in title:
        a, b = title.split(":", 1)
        line1 = esc(a + "：")
    else:
        return '<span class="h1-line">' + esc(title) + "</span>"
    segs = [s for s in re.split(r"[，,]", b) if s]
    if len(segs) <= 1:
        line2 = esc(b)
    else:
        head = "，".join(segs[:-1]) + "，"
        line2 = '<span class="h1-seg">' + esc(head) + '</span><span class="hl-red">' + esc(segs[-1]) + "</span>"
    return '<span class="h1-line">' + line1 + '</span><span class="h1-line">' + line2 + "</span>"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", required=True)
    ap.add_argument("--images", default="/workspace")
    ap.add_argument("--prefix", required=True)
    ap.add_argument("--out", default=None)
    ap.add_argument("--meta", default="")
    ap.add_argument("--source", default="")
    args = ap.parse_args()

    titles, body, tags = parse_md(args.md)
    title = titles[0]
    img_paths = sorted(glob.glob(str(Path(args.images) / (args.prefix + "*.png"))))
    if not img_paths:
        raise SystemExit(f"no PNG images found: {args.images}/{args.prefix}*.png")

    from PIL import Image

    w, h = Image.open(img_paths[0]).size
    size_label = f"{w}×{h}"
    out_path = Path(args.out) if args.out else Path(args.images) / f"{args.prefix.rstrip('_')}_一键发布.html"

    # plates
    plates = []
    for i, p in enumerate(img_paths):
        path = Path(p)
        stem = path.stem
        tail = stem[len(args.prefix):] if stem.startswith(args.prefix) else stem
        parts = tail.split("_", 1)
        no = parts[0] if parts[0].isdigit() else f"{i+1:02d}"
        name = parts[1] if len(parts) > 1 and parts[1] else path.stem
        src = "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")
        alt = f"配图 {no} {name}"
        plates.append(
            f'      <li class="plate" data-file="{esc(path.name)}">\n'
            f'        <button class="plate-open" type="button" data-idx="{i}" aria-label="放大第 {int(no) if no.isdigit() else i+1} 张 {esc(name)}">\n'
            f'          <img src="{src}" alt="{esc(alt)}">\n'
            f'          <span class="plate-label"><span class="plate-no">{esc(no)}</span><span class="plate-name">{esc(name)}</span></span>\n'
            f'        </button>\n'
            f'        <button class="save-img" type="button" data-idx="{i}">保存图片</button>\n'
            f'      </li>'
        )

    body_paras = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
    body_html = "\n".join("<p>" + esc(p) + "</p>" for p in body_paras)
    tags_text = " ".join(tags)
    copy_json = json.dumps(
        {"title": title, "titles": titles, "body": body, "tags": tags_text},
        ensure_ascii=False,
    ).replace("</", "<\\/")

    titles_html_parts = []
    marks = ["①", "②", "③"]
    for i, t in enumerate(titles):
        n = len(re.sub(r"\s+", "", t))
        tag = "主推" if i == 0 else "备选"
        solid = " solid" if i == 0 else ""
        titles_html_parts.append(
            '<li class="title-opt">'
            f'<span class="t-no">{marks[i]}</span>'
            f'<div><p class="t-text">{esc(t)}</p>'
            f'<p class="t-meta">{tag} · {n} 字</p></div>'
            f'<button class="copy-btn{solid}" type="button" data-copy="title-{i+1}">复制</button>'
            "</li>"
        )
    titles_html = "".join(titles_html_parts)

    body_len = len(re.sub(r"\s+", "", body))
    page = TEMPLATE
    repl = {
        "__TITLE__": esc(title),
        "__HERO_TITLE__": build_hero_title(title),
        "__META__": esc(args.meta) if args.meta else esc(title),
        "__SOURCE__": esc(args.source) if args.source else "公告原文",
        "__IMG_COUNT__": f"{len(img_paths):02d}",
        "__SIZE__": size_label,
        "__TITLE_LEN__": str(len(re.sub(r"\s+", "", title))),
        "__TITLE_COUNT__": str(len(titles)),
        "__TITLES_HTML__": titles_html,
        "__BODY_LEN__": str(body_len),
        "__TAG_COUNT__": f"{len(tags):02d}",
        "__PLATES__": "\n".join(plates),
        "__BODY_HTML__": body_html,
        "__TAGS_HTML__": "".join('<span class="tag">' + esc(t) + "</span>" for t in tags),
        "__COPY_JSON__": copy_json,
    }
    for k, v in repl.items():
        page = page.replace(k, v)
    out_path.write_text(page, encoding="utf-8")
    print(json.dumps({"html": str(out_path), "title": title, "body_chars": body_len, "tags": len(tags), "images": len(img_paths), "size": size_label}, ensure_ascii=False))


if __name__ == "__main__":
    main()
