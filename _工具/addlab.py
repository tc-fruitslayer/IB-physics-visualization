#!/usr/bin/env python3
"""Insert an extra lab into a topic page.
Usage: python3 _工具/addlab.py <slug> <lab.html> <lab.js> "<EN sidebar label>" "<ZH sidebar label>"
HTML is inserted before the #derive section; JS is appended inside the final <script>.
"""
import sys
from pathlib import Path
slug, hpath, jpath, len_, lzh = sys.argv[1:6]
p = Path("topics") / f"{slug}.html"
s = p.read_text(encoding="utf-8")
html = Path(hpath).read_text(encoding="utf-8").strip()
js = Path(jpath).read_text(encoding="utf-8").strip()
assert 'id="lab4"' not in s, "lab4 already present"
anchor = '<section class="card" id="derive">'
assert anchor in s
s = s.replace(anchor, html + "\n\n    " + anchor, 1)
import re as _re
m = _re.search(r'([ ]*)<a href="#derive">', s)
assert m, "derive link missing"
ind = m.group(1)
link = f'{ind}<a href="#lab4"><span class="en">Lab 4 · {len_}</span><span class="zh">实验 4 · {lzh}</span></a>\n'
s = s[:m.start()] + link + s[m.start():]
i = s.rfind('</script>')
s = s[:i] + "\n" + js + "\n" + s[i:]
p.write_text(s, encoding="utf-8")
print("lab4 ok", p.name, len(s))
