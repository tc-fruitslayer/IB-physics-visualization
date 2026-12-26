#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""IB DP Physics Visualization · 页面质量门禁

用法：
  python3 _工具/validate.py                 # 检查全部已完成主题页 + index.html
  python3 _工具/validate.py topics/a1-kinematics.html
"""
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLAN = json.loads((ROOT / '_工具' / 'plan.json').read_text(encoding='utf-8'))


class Refs(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs = []
        self.starttags = []

    def handle_starttag(self, tag, attrs):
        self.starttags.append(tag)
        for k, v in attrs:
            if k in ('href', 'src') and v:
                self.refs.append((tag, k, v))


def check_page(path: Path, t=None):
    errs = []
    if not path.exists():
        return ['文件不存在']
    s = path.read_text(encoding='utf-8')
    if len(s) < 12000:
        errs.append(f'文件太小 ({len(s)} bytes) < 12000')
    for tok in ('../vendor/katex/katex.min.css', '../vendor/katex/katex.min.js',
                '../vendor/katex/contrib/auto-render.min.js', '../assets/ibphys.css',
                '../assets/ibphys.js'):
        if tok not in s:
            errs.append(f'缺少本地引用: {tok}')
    if 'renderMathInElement' not in s and '../assets/ibphys.js' not in s:
        errs.append('缺少 KaTeX 渲染（renderMathInElement 或 assets/ibphys.js）')
    if 'data-lang-btn="en"' not in s or 'data-lang-btn="zh"' not in s:
        errs.append('缺少 EN/中文 切换按钮（data-lang-btn）')
    if 'class="zh"' not in s or 'class="en"' not in s:
        errs.append('缺少双语内容（.en / .zh）')
    if s.count('<canvas') < 2:
        errs.append(f'互动画布不足（<canvas> x{s.count("<canvas")}，至少 2 个）')
    if '{{' in s or 'TODO' in s or '@@' in s:
        errs.append('残留占位符 {{ / TODO / @@')
    if not re.search(r'<h1[ >]', s):
        errs.append('缺少 <h1>')
    if 'id="pagenav"' not in s:
        errs.append('缺少 nav#pagenav')
    if s.count('details class="sol"') + s.count('class="sol"') < 3:
        errs.append('练习题（details.sol）不足 3 道')
    if 'class="pp"' not in s:
        errs.append('缺少真题推荐（a.pp）')
    if 'class="lab' not in s:
        errs.append('缺少 .lab 模拟区')
    if s.count('class="lab') < 2:
        errs.append(f'.lab 模拟区不足 2 个（当前 {s.count("class=\"lab")}）')
    if t is not None:
        if t['id'] not in s:
            errs.append(f'页面未出现主题编号 {t["id"]}')
        if path.name != t['slug'] + '.html':
            errs.append(f'文件名应为 {t["slug"]}.html')
    if 'http://' in s or 'https://' in s:
        for m in re.finditer(r'(?:src|href|url\()\s*["\']?(https?://[^"\')>\s]+)', s):
            errs.append(f'外部资源: {m.group(1)}')
    p = Refs()
    try:
        p.feed(s)
    except Exception as e:
        errs.append(f'HTML 解析失败: {e}')
    for tag, k, ref in p.refs:
        if ref.startswith(('http://', 'https://', '#', 'data:', 'mailto:', 'javascript:', 'file:')):
            continue
        base = ref.split('#')[0].split('?')[0]
        if not base:
            continue
        target = (path.parent / base).resolve()
        if not target.exists():
            errs.append(f'断链 <{tag} {k}="{ref}">')
    return errs


def check_index():
    errs = []
    p = ROOT / 'index.html'
    if not p.exists():
        return ['index.html 不存在']
    s = p.read_text(encoding='utf-8')
    if len(s) < 8000:
        errs.append('index.html 太小')
    if '@@' in s:
        errs.append('index.html 残留 @@ 占位符')
    if 'data-lang-btn="en"' not in s or 'data-lang-btn="zh"' not in s:
        errs.append('index.html 缺少 EN/中文 切换')
    if 'IBPInitIndex' not in s:
        errs.append('index.html 缺少 IBPInitIndex 调用')
    if 'http://' in s or 'https://' in s:
        errs.append('index.html 含外部链接')
    return errs


def main():
    args = sys.argv[1:]
    if args:
        files = [Path(a).resolve() for a in args]
        bad = 0
        for f in files:
            t = next((x for x in PLAN['topics'] if (ROOT / x['file']).resolve() == f), None)
            errs = check_page(f, t)
            if errs:
                bad += 1
                print(f'FAIL {f.name}')
                for e in errs:
                    print('   -', e)
            else:
                kb = f.stat().st_size // 1024
                print(f'OK   {f.name} ({kb} KB)')
        sys.exit(1 if bad else 0)
    bad = 0
    done = 0
    for t in PLAN['topics']:
        f = ROOT / t['file']
        if f.exists() and f.stat().st_size > 1000:
            done += 1
            errs = check_page(f, t)
            if errs:
                bad += 1
                print(f'FAIL {f.name}')
                for e in errs:
                    print('   -', e)
            else:
                print(f'OK   {f.name} ({f.stat().st_size // 1024} KB)')
    errs = check_index()
    if errs:
        bad += 1
        print('FAIL index.html')
        for e in errs:
            print('   -', e)
    else:
        print('OK   index.html')
    print(f'--- pages {done}/{len(PLAN["topics"])}, failures {bad}')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
