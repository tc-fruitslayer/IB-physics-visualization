#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""IB DP Physics Visualization · 主题工具（夜间推进器）

用法：
  python3 _工具/topic_tool.py next [--count 1] [--json]   # 接下来待做的主题
  python3 _工具/topic_tool.py info a1                     # 单个主题元数据
  python3 _工具/topic_tool.py text a1                     # 抽取该主题 PDF 文本 → _工具/_work/<slug>/text.txt
  python3 _工具/topic_tool.py text a1 --stdout
  python3 _工具/topic_tool.py render a1 [--dpi 130] [--first 4]  # 渲染开头若干页 PNG
  python3 _工具/topic_tool.py status                      # 进度概览

状态判定：topics/<slug>.html 存在且 > 6000 字节 = 完成（不回写 plan.json）。
PDF 页码 = 书页码 + 11（page_offset）。
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLAN = json.loads((ROOT / '_工具' / 'plan.json').read_text(encoding='utf-8'))
WORK = ROOT / '_工具' / '_work'


def find(tid):
    for t in PLAN['topics']:
        if t['id'].lower() == tid.lower() or t['slug'] == tid:
            return t
    raise SystemExit(f'找不到主题 {tid}')


def is_done(t):
    p = ROOT / t['file']
    return p.exists() and p.stat().st_size > 6000


def next_topics(n):
    return [t for t in PLAN['topics'] if not is_done(t)][:max(1, n)]


def cmd_next(a):
    pick = next_topics(a.count)
    if not pick:
        print('ALL_DONE 所有 24 个主题均已完成')
        return
    if a.json:
        print(json.dumps(pick, ensure_ascii=False, indent=1))
        return
    for t in pick:
        print(f'{t["id"]}\t{t["title_en"]}\t{t["title_zh"]}\tbook p.{t["pages"][0]}-{t["pages"][1]}\t{t["file"]}\t{t["slug"]}')


def cmd_info(a):
    print(json.dumps(find(a.id), ensure_ascii=False, indent=1))


def cmd_text(a):
    import pymupdf
    t = find(a.id)
    import os
    doc = pymupdf.open(os.environ.get('IB_PHYSICS_PDF') or PLAN['pdf'])
    off = PLAN['page_offset']
    parts = []
    for bk in range(t['pages'][0], t['pages'][1] + 1):
        pno = bk + off - 1
        if pno < 0 or pno >= doc.page_count:
            continue
        parts.append(f'\n===== book p.{bk} (PDF p.{pno+1}) =====\n' + doc[pno].get_text())
    body = ''.join(parts)
    if a.stdout:
        print(body)
        return
    d = WORK / t['slug']
    d.mkdir(parents=True, exist_ok=True)
    out = d / 'text.txt'
    out.write_text(body, encoding='utf-8')
    print(f'{out}  ({len(body)} chars, book p.{t["pages"][0]}-{t["pages"][1]})')


def cmd_render(a):
    import pymupdf
    t = find(a.id)
    import os
    doc = pymupdf.open(os.environ.get('IB_PHYSICS_PDF') or PLAN['pdf'])
    off = PLAN['page_offset']
    d = WORK / t['slug']
    d.mkdir(parents=True, exist_ok=True)
    pages = list(range(t['pages'][0], t['pages'][1] + 1))
    if a.first:
        pages = pages[:a.first]
    for bk in pages:
        pno = bk + off - 1
        png = d / f'book-{bk:03d}.png'
        if not png.exists():
            doc[pno].get_pixmap(dpi=a.dpi).save(str(png))
        print(png)


def cmd_status(a):
    done = [t for t in PLAN['topics'] if is_done(t)]
    print(f'done {len(done)}/{len(PLAN["topics"])} ({len(done)/len(PLAN["topics"])*100:.1f}%)')
    for th, meta in PLAN['themes'].items():
        ts = [t for t in PLAN['topics'] if t['theme'] == th]
        d = sum(1 for t in ts if is_done(t))
        print(f'  {th} {meta["name_en"]:<40} {d}/{len(ts)}')
    pend = [t for t in PLAN['topics'] if not is_done(t)]
    if pend:
        print('next:', ', '.join(t['id'] for t in pend[:4]))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('next'); p.add_argument('--count', type=int, default=1); p.add_argument('--json', action='store_true')
    p = sub.add_parser('info'); p.add_argument('id')
    p = sub.add_parser('text'); p.add_argument('id'); p.add_argument('--stdout', action='store_true')
    p = sub.add_parser('render'); p.add_argument('id'); p.add_argument('--dpi', type=int, default=130); p.add_argument('--first', type=int, default=0)
    sub.add_parser('status')
    args = ap.parse_args()
    {'next': cmd_next, 'info': cmd_info, 'text': cmd_text, 'render': cmd_render, 'status': cmd_status}[args.cmd](args)
