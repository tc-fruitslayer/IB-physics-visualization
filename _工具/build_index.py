#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""IB DP Physics Visualization · 索引 / 进度 / 上下节导航生成器

每次新增或修改 topics/*.html 后运行：
    python3 _工具/build_index.py

产物：
  - index.html  （全书目录 · 双语 · 搜索 / 主题筛选 / 进度）
  - 进度.md     （自动生成，手改为覆盖）
  - 向每个已完成 topics/*.html 注入上一节 / 下一节导航（PAGENAV 标记之间）
"""
import datetime as dt
import html as H
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLAN = json.loads((ROOT / '_工具' / 'plan.json').read_text(encoding='utf-8'))
THEMES = PLAN['themes']


def esc(t):
    return H.escape(str(t), quote=True)


def is_done(t):
    p = ROOT / t['file']
    return p.exists() and p.stat().st_size > 6000


def done_count():
    return sum(1 for t in PLAN['topics'] if is_done(t))


def inject_pagenav():
    topics = PLAN['topics']
    done = [i for i, t in enumerate(topics) if is_done(t)]
    dset = set(done)
    for i in done:
        t = topics[i]
        p = ROOT / t['file']
        src = p.read_text(encoding='utf-8')
        if 'PAGENAV:START' not in src:
            continue
        prev_i = next((j for j in range(i - 1, -1, -1) if j in dset), None)
        next_i = next((j for j in range(i + 1, len(topics)) if j in dset), None)
        if prev_i is not None:
            ps = topics[prev_i]
            left = (f'<a class="pv" href="{esc(ps["slug"])}.html"><small>← Previous · 上一节</small>'
                    f'<span class="en">§{esc(ps["id"])} {esc(ps["title_en"])}</span>'
                    f'<span class="zh">§{esc(ps["id"])} {esc(ps["title_zh"])}</span></a>')
        else:
            left = '<span class="pv dis"><small>← Previous</small>Start of book · 全书第一节</span>'
        if next_i is not None:
            ns = topics[next_i]
            right = (f'<a class="pv next" href="{esc(ns["slug"])}.html"><small>Next · 下一节 →</small>'
                     f'<span class="en">§{esc(ns["id"])} {esc(ns["title_en"])}</span>'
                     f'<span class="zh">§{esc(ns["id"])} {esc(ns["title_zh"])}</span></a>')
        else:
            right = '<span class="pv next dis"><small>Next →</small>End of book · 全书完</span>'
        nav = f'\n{left}\n<a class="pv home" href="../index.html">Contents · 目录</a>\n{right}\n'
        src = re.sub(r'<!-- PAGENAV:START -->.*?<!-- PAGENAV:END -->',
                     f'<!-- PAGENAV:START -->{nav}<!-- PAGENAV:END -->', src, flags=re.S)
        p.write_text(src, encoding='utf-8')


def build_progress():
    total = len(PLAN['topics'])
    done = [t for t in PLAN['topics'] if is_done(t)]
    pending = [t for t in PLAN['topics'] if not is_done(t)]
    today = dt.date.today().isoformat()
    L = []
    L.append('---')
    L.append('status: 进行中' if pending else 'status: 已完成')
    L.append('category: IB DP Physics')
    L.append('type: 自动进度')
    L.append('tags:')
    L.append('  - IB')
    L.append('  - Physics')
    L.append('  - 可视化')
    L.append('  - 学习进度')
    L.append('auto: IB DP Physics Visualization/_工具/build_index.py')
    L.append(f'updated: {today}')
    L.append('---')
    L.append('')
    L.append('# IB DP Physics 可视化 · 进度')
    L.append('')
    L.append('> 自动生成，手改会被覆盖。数据源：`_工具/plan.json` + `topics/*.html`。')
    L.append('> 每晚推进：`_工具/topic_tool.py next` → 写一页 `topics/<slug>.html` → `validate.py` → `build_index.py`。')
    L.append('')
    L.append('## 总览')
    L.append('')
    L.append(f'- 全书：5 个主题（A–E）· {total} 个子主题（对应教材 616 页）')
    L.append(f'- 已完成：**{len(done)} / {total}**（{len(done)/total*100:.1f}%）')
    if done:
        last = max(done, key=lambda t: (ROOT / t['file']).stat().st_mtime)
        L.append(f'- 最近完成：§{last["id"]} {last["title_en"]}（`{last["file"]}`）')
    if pending:
        nxt = pending[0]
        L.append(f'- 下一个小节：§{nxt["id"]} {nxt["title_en"]}（书 p.{nxt["pages"][0]}–{nxt["pages"][1]}）')
    else:
        L.append('- ✅ 全书 24 个子主题均已完成')
    L.append('')
    L.append('## 主题进度')
    L.append('')
    L.append('| 主题 | 子主题 | 完成 | 状态 |')
    L.append('|---|---:|---:|---|')
    for th, meta in THEMES.items():
        ts = [t for t in PLAN['topics'] if t['theme'] == th]
        d = sum(1 for t in ts if is_done(t))
        st = '✅' if d == len(ts) else ('🟡' if d else '⬜')
        L.append(f'| **{th}** {meta["name_zh"]} · {meta["name_en"]} | {len(ts)} | {d} | {st} |')
    L.append('')
    L.append('## 已完成页面')
    L.append('')
    if done:
        for t in done:
            p = ROOT / t['file']
            mt = dt.datetime.fromtimestamp(p.stat().st_mtime).strftime('%m-%d %H:%M')
            kb = p.stat().st_size // 1024
            L.append(f'- §{t["id"]} {t["title_en"]} / {t["title_zh"]} — [`{t["slug"]}.html`]({t["file"]})（{kb} KB，{mt}）')
    else:
        L.append('（还没有生成页面）')
    L.append('')
    if pending:
        L.append('## 队列（待生成）')
        L.append('')
        for t in pending:
            L.append(f'- §{t["id"]} {t["title_en"]} / {t["title_zh"]} — 书 p.{t["pages"][0]}–{t["pages"][1]}')
        L.append('')
    (ROOT / '进度.md').write_text('\n'.join(L), encoding='utf-8')


def build_toc():
    out = []
    for th, meta in THEMES.items():
        ts = [t for t in PLAN['topics'] if t['theme'] == th]
        d = sum(1 for t in ts if is_done(t))
        cards = []
        for t in ts:
            done = is_done(t)
            search = ' '.join([t['id'], t['title_en'], t['title_zh'], t['tagline_en'], t['tagline_zh'], meta['name_en'], meta['name_zh']]).lower()
            lvl_cls = 'lvl hl' if 'HL only' in t['level'] else 'lvl'
            lvl_txt = 'HL only' if 'HL only' in t['level'] else 'SL + HL'
            if done:
                cards.append(f'''
<a class="tcard" href="{esc(t['file'])}" data-theme="{th}" data-search="{esc(search)}" style="--thc:{meta['color']}">
  <div class="row1"><span class="tid">§{esc(t['id'])}</span><span class="{lvl_cls}">{lvl_txt}</span></div>
  <h3><span class="en">{esc(t['title_en'])}</span><span class="zh">{esc(t['title_zh'])}</span></h3>
  <p><span class="en">{esc(t['tagline_en'])}</span><span class="zh">{esc(t['tagline_zh'])}</span></p>
  <div class="meta"><span class="pill acc">{lab_count(t)} labs</span><span class="pill">p.{t['pages'][0]}–{t['pages'][1]}</span><span class="pill">exam questions</span></div>
  <div class="go"><span><span class="en">Open topic</span><span class="zh">进入主题</span></span><span class="arrow">→</span></div>
</a>''')
            else:
                cards.append(f'''
<div class="tcard pending" data-theme="{th}" data-search="{esc(search)}" style="--thc:{meta['color']}">
  <div class="row1"><span class="tid">§{esc(t['id'])}</span><span class="{lvl_cls}">{lvl_txt}</span></div>
  <h3><span class="en">{esc(t['title_en'])}</span><span class="zh">{esc(t['title_zh'])}</span></h3>
  <p><span class="en">{esc(t['tagline_en'])}</span><span class="zh">{esc(t['tagline_zh'])}</span></p>
  <div class="meta"><span class="pill">p.{t['pages'][0]}–{t['pages'][1]}</span><span class="pill">in the lab queue</span></div>
  <div class="go"><span><span class="en">Coming soon</span><span class="zh">夜间生成中</span></span><span class="arrow">○</span></div>
</div>''')
        out.append(f'''
<section class="themeblock" id="theme-{th}" style="--thc:{meta['color']}">
  <div class="themehead">
    <div class="themebadge">{th}</div>
    <div class="tt">
      <div class="k">Theme {th} · {len(ts)} subtopics</div>
      <h2><span class="en">{esc(meta['name_en'])}</span><span class="zh">{esc(meta['name_zh'])}</span><small><span class="en">{esc(meta['name_zh'])}</span><span class="zh">{esc(meta['name_en'])}</span></small></h2>
    </div>
    <div class="tprog"><b>{d}</b> / {len(ts)} <span class="en">ready</span><span class="zh">已完成</span></div>
  </div>
  <div class="tgrid">{''.join(cards)}
  </div>
</section>''')
    return '\n'.join(out)


INDEX_TEMPLATE = r'''<!DOCTYPE html>
<html lang="en" data-lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>IB DP Physics · Visual Lab — 24 interactive topics from the Hodder 2023 coursebook</title>
<script>(function(){try{var l=localStorage.getItem('ibphys_lang_v1');if(l==='zh'||l==='en')document.documentElement.setAttribute('data-lang',l);}catch(e){}})();</script>
<link rel="stylesheet" href="vendor/katex/katex.min.css">
<link rel="stylesheet" href="assets/ibphys.css">
</head>
<body data-theme="A">
<header class="topbar">
  <div class="inner">
    <a class="brand" href="index.html">
      <span class="logo">φ</span>
      <span><span class="bname">IB DP Physics · Visual Lab</span><br><span class="bsub">Hodder 2023 · 2025 syllabus</span></span>
    </a>
    <div class="crumb"><span class="sep">/</span><span>Contents</span></div>
    <div class="spacer"></div>
    <div class="langswitch" role="group" aria-label="Language">
      <button type="button" data-lang-btn="en" aria-pressed="true">EN</button>
      <button type="button" data-lang-btn="zh" aria-pressed="false">中文</button>
    </div>
  </div>
</header>

<div class="container">
  <section class="hero">
    <span class="eyebrow"><span class="dot"></span>IB DP Physics · Visual Lab · 2025 syllabus</span>
    <h1><span class="en">Physics, you can <em>play</em> with.</span><span class="zh">可以「<em>玩</em>」的物理。</span></h1>
    <p class="sub"><span class="en">Every subtopic of <strong>Physics for the IB Diploma</strong> (Hodder Education, 3rd edition, 2023) turned into a hands-on lab: clean notes, draggable simulations, exam traps and real past-paper picks — all in one offline page.</span><span class="zh">把 <strong>Physics for the IB Diploma</strong>（Hodder 第三版，2023）的每个子主题做成一间随手可进的实验室：精炼笔记、可拖动的模拟、考场陷阱与真题精选——全部离线，一页讲透。</span></p>
    <div class="bookline">
      <span>📘 John Allum · <em>Physics for the IB Diploma</em> · 3rd ed. 2023</span>
      <span>📄 Book pp. 1–601 · 24 subtopics</span>
      <span>🔌 Fully offline · <span class="en">local KaTeX + Canvas</span><span class="zh">本地 KaTeX + Canvas</span></span>
    </div>
    <div class="stats">
      <div class="stat"><b>24</b><span class="en">subtopics</span><span class="zh">子主题</span></div>
      <div class="stat"><b>@@SIMS@@</b><span class="en">interactive labs</span><span class="zh">互动实验</span></div>
      <div class="stat"><b>@@DONE@@</b><span class="en">topics ready</span><span class="zh">已完成</span></div>
      <div class="progress-wrap">
        <div class="pbar"><i style="width:@@PCT@@%"></i></div>
        <div class="plabel"><span>@@PCT@@% <span class="en">built</span><span class="zh">已建成</span></span><span>@@DONE@@ / 24</span></div>
      </div>
    </div>
    <div class="hero-actions">
      @@CONT@@
      <a class="btn ghost" href="#theme-A">A · <span class="en">Space, time and motion</span><span class="zh">空间、时间与运动</span></a>
      <a class="btn ghost" href="#howto"><span class="en">How to use this site</span><span class="zh">怎么用这套页面</span></a>
    </div>
  </section>

  <div class="toolbar" id="toolbar">
    <div class="filters">
      <button type="button" class="fbtn on" data-filter="all"><span class="en">All</span><span class="zh">全部</span> <span class="cnt">24</span></button>
      <button type="button" class="fbtn" data-filter="A"><span class="tdot" style="background:#4f46e5"></span>A · <span class="en">Motion</span><span class="zh">运动</span> <span class="cnt">5</span></button>
      <button type="button" class="fbtn" data-filter="B"><span class="tdot" style="background:#0d9488"></span>B · <span class="en">Matter</span><span class="zh">物质</span> <span class="cnt">5</span></button>
      <button type="button" class="fbtn" data-filter="C"><span class="tdot" style="background:#0284c7"></span>C · <span class="en">Waves</span><span class="zh">波</span> <span class="cnt">5</span></button>
      <button type="button" class="fbtn" data-filter="D"><span class="tdot" style="background:#d97706"></span>D · <span class="en">Fields</span><span class="zh">场</span> <span class="cnt">4</span></button>
      <button type="button" class="fbtn" data-filter="E"><span class="tdot" style="background:#e11d48"></span>E · <span class="en">Nuclear & quantum</span><span class="zh">核与量子</span> <span class="cnt">5</span></button>
    </div>
    <div class="searchrow">
      <div class="searchbox">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#101828" stroke-width="2.2"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
        <input id="q" type="search" placeholder="Search topics — projectile, refraction, entropy, half-life, photoelectric…" autocomplete="off">
      </div>
      <span class="hint" id="qhint"></span>
    </div>
  </div>

  <main id="chapters">
@@TOC@@
  </main>

  <section class="howto" id="howto">
    <h3><span class="en">How each topic is built</span><span class="zh">每个主题页是怎么搭的</span></h3>
    <p><span class="en">One page per subtopic of the book. Switch <strong>EN / 中文</strong> any time from the top-right toggle — your choice is remembered. Everything runs locally: no internet needed.</span><span class="zh">每个子主题一页。右上角随时切换 <strong>EN / 中文</strong>，选择会被记住。全部资源本地运行，不联网也能打开。</span></p>
    <ol>
      <li><b>① Notes · 精讲</b><span class="en">The whole subtopic distilled into definitions, formulas (KaTeX), graphs and worked logic.</span><span class="zh">把整节内容压成定义、公式（KaTeX）、图像与推导逻辑。</span></li>
      <li><b>② Labs · 互动模拟</b><span class="en">Drag a slider, launch a particle, watch the graph move with the physics — every sim gives live numbers.</span><span class="zh">拖滑块、发射粒子、让曲线跟着物理实时变化，读数同步更新。</span></li>
      <li><b>③ Exam toolkit · 考场工具</b><span class="en">Command terms, typical IB traps, and the exact sentence starters examiners reward.</span><span class="zh">指令词、IB 常见陷阱，以及考官想看到的答题句式。</span></li>
      <li><b>④ Questions · 题目 + 真题</b><span class="en">Exam-style questions with full marking points, plus real 2025–2026 past-paper questions linked to the original PDF.</span><span class="zh">带完整评分点的仿真题，外加 2025–2026 新大纲真题（可点开原卷）。</span></li>
    </ol>
  </section>

  <div class="foot">
    <span>IB DP Physics · Visual Lab · <span class="en">built nightly, subtopic by subtopic</span><span class="zh">每晚自动推进，一个子主题一个子主题地建</span> · updated @@TODAY@@</span>
    <span class="alpha">Physics for the IB Diploma, John Allum, Hodder Education 2023 — companion notes, not a substitute for the book.</span>
  </div>
</div>

<script src="vendor/katex/katex.min.js"></script>
<script src="vendor/katex/contrib/auto-render.min.js"></script>
<script src="assets/ibphys.js"></script>
<script>IBPInitIndex();</script>
</body>
</html>
'''


def lab_count(t):
    fp = ROOT / t['file']
    if fp.exists():
        import re
        return len(re.findall(r'<section class="lab"', fp.read_text(encoding='utf-8')))
    return len(t['sims'])


def build_index():
    topics = PLAN['topics']
    total = len(topics)
    done = [t for t in topics if is_done(t)]
    pending = [t for t in topics if not is_done(t)]
    pct = len(done) / total * 100
    sims = sum(lab_count(t) for t in topics)
    today = dt.date.today().isoformat()
    if done:
        cont = f'<a class="btn primary" href="{esc(done[0]["file"])}"><span class="en">Start reading → {esc(done[0]["id"])} {esc(done[0]["title_en"])}</span><span class="zh">开始阅读 → {esc(done[0]["id"])} {esc(done[0]["title_zh"])}</span></a>'
    else:
        cont = '<span class="btn primary dis">First topic is being built · 第一节生成中</span>'
    html = INDEX_TEMPLATE
    for k, v in {
        '@@TODAY@@': today,
        '@@DONE@@': str(len(done)),
        '@@PCT@@': f'{pct:.0f}',
        '@@SIMS@@': str(sims),
        '@@TOC@@': build_toc(),
        '@@CONT@@': cont,
    }.items():
        html = html.replace(k, v)
    (ROOT / 'index.html').write_text(html, encoding='utf-8')


def main():
    inject_pagenav()
    build_index()
    build_progress()
    d = done_count()
    print(f'built index.html · 进度.md · pagenav — done {d}/{len(PLAN["topics"])}')


if __name__ == '__main__':
    main()
