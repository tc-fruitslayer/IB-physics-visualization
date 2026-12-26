#!/usr/bin/env python3
"""Insert a numbered Canvas lab into a topic page (any number N, e.g. 3 or 4).
Usage: python3 _工具/insert_lab.py <slug> <N> <lab.html> <lab.js> "<EN sidebar label>" "<ZH sidebar label>"
HTML is inserted before the next existing lab (or before #derive); the sidebar link is placed after
the link of lab N-1; JS is appended inside the final <script>. After insertion the lab count text
(N labs / N interactive labs) is refreshed in tmeta + sidefoot.
"""
import sys, re
from pathlib import Path

slug, num, hpath, jpath, len_, lzh = sys.argv[1:7]
num = int(num)
p = Path("topics") / f"{slug}.html"
s = p.read_text(encoding="utf-8")
html = Path(hpath).read_text(encoding="utf-8").strip()
js = Path(jpath).read_text(encoding="utf-8").strip()
assert f'id="lab{num}"' not in s, f"lab{num} already present"
# find next lab number present that is > num
nums = [int(x) for x in re.findall(r'<section class="lab" id="lab(\d+)"', s)]
nxt = sorted([n for n in nums if n > num])
if nxt:
    anchor = f'<section class="lab" id="lab{nxt[0]}">'
else:
    anchor = '<section class="card" id="derive">'
assert anchor in s, "anchor missing: " + anchor
s = s.replace(anchor, html + "\n\n    " + anchor, 1)
# sidebar link after lab N-1 link
prev = f'<a href="#lab{num-1}">'
m = re.search(r'([ ]*)' + re.escape(prev) + r'.*?</a>\n', s, re.S)
assert m, "previous sidebar link missing"
ind = m.group(1)
link = f'{ind}<a href="#lab{num}"><span class="en">Lab {num} · {len_}</span><span class="zh">实验 {num} · {lzh}</span></a>\n'
s = s[:m.end()] + link + s[m.end():]
# JS append
i = s.rfind('</script>')
assert i > 0
s = s[:i] + "\n" + js + "\n" + s[i:]
# refresh counts
labs = len(re.findall(r'<section class="lab"', s))
s = re.sub(r'<span class="en">\d+ labs</span><span class="zh">\d+ 个实验</span>',
           f'<span class="en">{labs} labs</span><span class="zh">{labs} 个实验</span>', s)
s = re.sub(r'\d+ interactive labs · \d+ exam-style questions', f'{labs} interactive labs · 7 exam-style questions', s)
s = re.sub(r'\d+ 个互动实验 · \d+ 道仿真考题', f'{labs} 个互动实验 · 7 道仿真考题', s)
p.write_text(s, encoding="utf-8")
print("lab%d ok" % num, p.name, labs, len(s))
