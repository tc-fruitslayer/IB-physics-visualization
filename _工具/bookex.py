#!/usr/bin/env python3
"""Insert a faithful "From the book · Worked examples" card into a topic page.
Usage (from repo root): python3 _工具/bookex.py <slug> <html-file>
The HTML file must contain the full <section class="card bookex" id="bookex"> ... </section>.
The script inserts the section before <section class="card" id="exam">, adds a sidebar link after
the #derive link, and bumps the lab count text from 3 to 4 if a 4th lab exists.
"""
import sys, re
from pathlib import Path

def main():
    slug, frag_path = sys.argv[1], sys.argv[2]
    p = Path("topics") / f"{slug}.html"
    s = p.read_text(encoding="utf-8")
    frag = Path(frag_path).read_text(encoding="utf-8").strip()
    if 'id="bookex"' in s:
        # replace existing section
        s = re.sub(r'<section class="card bookex" id="bookex">.*?</section>\n*', '', s, flags=re.S)
    assert '<section class="card" id="exam">' in s, "exam anchor missing"
    s = s.replace('<section class="card" id="exam">', frag + '\n\n    <section class="card" id="exam">', 1)
    # sidebar link
    if 'href="#bookex"' not in s:
        m = re.search(r'(<a href="#derive">.*?</a>\n)', s, re.S)
        assert m, "derive link missing"
        link = '      <a href="#bookex"><span class="en">Book worked examples</span><span class="zh">教材例题精解</span></a>\n'
        s = s[:m.end()] + link + s[m.end():]
    # update counts if lab4 present
    if 'id="lab4"' in s:
        s = s.replace('<span class="en">3 labs</span><span class="zh">3 个实验</span>', '<span class="en">4 labs</span><span class="zh">4 个实验</span>')
        s = s.replace('3 interactive labs · 6 exam-style questions', '4 interactive labs · 7 exam-style questions')
        s = s.replace('3 个互动实验 · 6 道仿真考题', '4 个互动实验 · 7 道仿真考题')
    p.write_text(s, encoding="utf-8")
    print("bookex ok", p.name, len(s))

if __name__ == '__main__':
    main()
