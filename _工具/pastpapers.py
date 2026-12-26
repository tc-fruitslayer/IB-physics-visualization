#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""IB DP Physics Visualization · 真题推荐生成器

从 `~/Desktop/EDU/_真题分类库/IB物理`（新大纲 2025-05 → 2026-05 的 671 道题）里
为 24 个新大纲主题各挑一组真题，写到 data/pastpapers.json；
另提供 `fragment <topic-id>` 输出可直接粘进主题页的 HTML 片段。

用法：
  python3 _工具/pastpapers.py build
  python3 _工具/pastpapers.py fragment a1
  python3 _工具/pastpapers.py show a1
"""
import html
import json
import re
import sys
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EDU = ROOT.parent
BANK = EDU / '_真题分类库' / 'IB物理'
PAPERS = EDU / '_IB真题库' / 'IB DP Physics'
OUT = ROOT / 'data' / 'pastpapers.json'

# topic-id -> (bank topics, must-match regex, exclude regex, target counts {paper: n})
RULES = {
    'a1': (['kin'], r'projectile|acceleration|displacement|velocity|speed|thrown|dropped|ball|car|uniform|cliff|ramp|motion', r'circular|force|momentum|energy|gravit|relativ|wave|field|roll|spaceship|observer|doppler|sound|skater|spring|pendulum|simple harmonic|angular|torque|pressure|magnetic|electric|ideal gas|nucleus|string|planet', {'P1A': 5, 'P2': 2}),
    'a2': (['force', 'circ'], r'force|momentum|impulse|friction|newton|collision|circular|centripetal|tension|inclined|collid|explosion|drag|terminal|balloon|bubble|buoyancy|blocks|toy gun|bar', r'gravit|orbit|satellite|relativ|wave|field|energy|rolling|torque|moment of inertia|electric|magnetic|spring|oscillat|SHM|planet', {'P1A': 5, 'P2': 2}),
    'a3': (['energy'], r'work done|work|kinetic energy|potential energy|gravitational potential|elastic|efficien|power|energy transfer|energy density|sankey|joule|watt|raises|pump|motor|lift|spring constant', r'gravit.*field|orbit|satellite|nuclear|fission|fusion|photon|energy level|binding|ideal gas|internal energy|temperature|specific heat|wien|black body|oscillat|simple harmonic|potential difference|capacitor|equipotential|de broglie|magnet|coil|electromagnetic', {'P1A': 5, 'P2': 2}),
    'a4': (['force', 'circ', 'energy'], r'torque|moment of inertia|angular|rotat|rolling|rigid|axis|flywheel|rad s|revolution|angular momentum|disc|wheel|skater|cylinder', r'gravit|orbit|satellite|magnetic|electric|field|potential', {'P1A': 5, 'P2': 1}),
    'a5': (['rel'], r'.', r'^$', {'P1A': 5, 'P2': 2}),
    'b1': (['thermal'], r'temperature|heat|internal energy|specific heat|specific latent|latent|conduct|convect|radiat|black body|blackbody|kelvin|thermal|melting|vapour|vapor|evaporat|ice|copper rod|glass|solid|liquid|boil', r'greenhouse|albedo|ideal gas|diatomic|entropy|cycle|carnot|p–v|thermistor|kinetic theory|moles|maxwell|gas molecule|monatomic gas|containers are filled', {'P1A': 5, 'P2': 2}),
    'b2': (['energyp', 'thermal'], r'greenhouse|albedo|emissiv|surface temperature|atmosphere|climate|global warming|earth|solar|balance|black body|radiat', r'nuclear|fission|stellar|luminosity|star|orbit|planet|gas molecule', {'P1A': 5, 'P2': 1}),
    'b3': (['thermal'], r'ideal gas|gas|molecule|pressure|volume|moles|boltzmann|maxwell|kinetic|piston|cylinder|density|kelvin|number of atoms|monatomic|diatomic|gas constant|mean kinetic', r'heat engine|p–v|cycle|entropy|carnot|first law|greenhouse|latent|specific heat|conduct', {'P1A': 5, 'P2': 2}),
    'b4': (['thermal'], r'first law|second law|p–v|pv diagram|cycle|adiabatic|isothermal|isobaric|isochoric|entropy|carnot|heat engine|refrigerat|efficien|internal energy|thermodynamic|work done on|work done by|heat engine', r'greenhouse|albedo|liquid into a solid|melting point', {'P1A': 5, 'P2': 2}),
    'b5': (['elec'], r'circuit|resistor|current|voltage|battery|resist|ohm|lamp|diode|power|series|parallel|divider|thermistor|ldr|internal|electromotive|emf|charge|capacitor|wire|cell', r'magnet|induct|gravit|nuclear|photon|wave|equipotential|isolated point charges|point charges|field lines|electron|photoelectric', {'P1A': 5, 'P2': 2}),
    'c1': (['shm'], r'simple harmonic|shm|oscillat|pendulum|spring|amplitude|frequency|period|displacement|restoring|damping|resonance|sin\(|cos\(', r'standing wave|doppler|pipe|string.*wave|node|antinode|inertial frame|relativ', {'P1A': 5, 'P2': 2}),
    'c2': (['wave'], r'wavelength|frequency|wave speed|transverse|longitudinal|electromagnetic|vacuum|period|phase|amplitude|wave equation|travelling wave|waves, X and Y|sound wave|medium|refractive index', r'critical angle|doppler|interference|diffraction|slit|standing|resonance|refract|polaris|double|fringe|node|solar|drone|circular|loudspeaker|greenhouse|albedo', {'P1A': 5, 'P2': 2}),
    'c3': (['wave'], r'refract|reflect|diffract|interfer|slit|grating|polaris|snell|total internal|critical angle|path difference|fringe|thin film|malus|brewster|intensity|constructive|destructive', r'standing wave|open pipe|closed pipe|harmonic|doppler', {'P1A': 5, 'P2': 2}),
    'c4': (['wave', 'shm'], r'standing wave|stationary|resonance|harmonic|node|antinode|string|pipe|fundamental|overtone|resonat', r'doppler', {'P1A': 5, 'P2': 2}),
    'c5': (['wave', 'astro'], r'doppler|redshift|red shift|frequency shift|observ|wavelength.*shift|reced|blue shift|expanding|galax|source.*moving|moving.*source|sound source', r'standing|pipe|slit|interference|two sources of light', {'P1A': 5, 'P2': 1}),
    'd1': (['circ', 'astro', 'rel'], r'gravit|orbit|satellite|planet|kepler|escape|potential|field strength|period|density|radius|binary|geostationary|mass of the sun|free fall', r'electric|magnetic|doppler|redshift|luminos|sequence|supernova|parallax|cepheid|star|galax|energy level|relativ', {'P1A': 5, 'P2': 2}),
    'd2': (['elec', 'mag'], r'electric field|electric force|charge|coulomb|electric potential|magnetic field|magnetic force|wire|flux|tesla|permittiv|permeab|parallel plates|point charge|equipotential|uniform field', r'circuit|resistor|battery|lamp|diode|thermistor|induction|transformer|generator|emf|coil|solenoid|accelerat|deflect|mass spectrom|velocity selector|circular path|charged particle|electron|capacitor|current-carrying wire|dissipates|electromagnetic wave|ring with a radius|Two wires, X and Y', {'P1A': 5, 'P2': 2}),
    'd3': (['mag', 'elec'], r'charged particle|electron|proton|electric field|magnetic field|deflect|velocity selector|mass spectrom|accelerat|circular path|beam|ion|charge-to-mass|drift|both an electric|uniform magnetic|uniform electric|potential difference', r'circuit|resistor|battery|induction|transformer|generator|coil|solenoid|gravit|photoelectric|energy level|orbital', {'P1A': 5, 'P2': 2}),
    'd4': (['mag'], r'induction|induced|emf|flux|faraday|lenz|transformer|generator|solenoid|coil|alternating|rms|peak|turns|primary|secondary|root mean|rotation.*coil|magnet.*coil|wire.*field', r'electric field|charged particle|mass spectrom|parallel wires|force on.*wire', {'P1A': 5, 'P2': 2}),
    'e1': (['atomic'], r'bohr|energy level|spectrum|spectral|atom|nucleus|rutherford|orbit|ionis|photon|hydrogen|ultraviolet|balmer|lyman|ground state|excited|alpha particle.*deflect|scattering|electron.*energy', r'photoelectric|work function|threshold frequency|stopping|compton|radioactiv|half-life|fission|fusion|decay', {'P1A': 5, 'P2': 1}),
    'e2': (['atomic'], r'photoelectric|work function|threshold|stopping|photon|de broglie|uncertainty|compton|electron microscope|matter wave|quantis|planck|h /|zero-point|potential well|infinite|box|momentum.*electron|diffract', r'bohr|energy level|spectrum|hydrogen|radioactiv|nucleus|fission|fusion|decay', {'P1A': 5, 'P2': 2}),
    'e3': (['nucl'], r'half-life|half life|decay|activity|radioactiv|alpha|beta|gamma|becquerel|isotope|nucleus|penetrat|absorp|count|dose|carbon|radiation|emission|background|decay constant', r'fission|fusion|reactor|binding energy|mass defect|star|chain reaction', {'P1A': 5, 'P2': 2}),
    'e4': (['nucl'], r'fission|fragment|binding energy|mass defect|chain reaction|reactor|moderator|fuel|uranium|plutonium|u-235|u – 235|mass number|rest mass|energy released|neutron.*fission|energy per nucleon|mass of.*u', r'half-life|activity|gamma|fusion|star|luminosity|main sequence|radium|alpha decay|stationary isotope|\bra\b', {'P1A': 5, 'P2': 2}),
    'e5': (['astro', 'nucl'], r'fusion|star|sun|luminosity|main sequence|red giant|white dwarf|supernova|hydrogen|helium|proton|core|brightness|stefan|wien|black hole|neutron|evolution|life cycle|supergiant|nebula|parallax|cepheid|apparent magnitude|energy level|surface temperature', r'galax|redshift|big bang|cosmology|planet|orbit|satellite|greenhouse|albedo|reactor|alpha decay|decays via|parallel plates|proton is accelerated', {'P1A': 5, 'P2': 2}),
}

# 手工指定（自动规则被噪声污染的小节）
OVERRIDES = {
    'c2': [
        ('2026-05 May', 'P1A', 'HL', 'TZ2', 19),
        ('2025-05 May', 'P1A', 'HL', 'TZ2', 18),
        ('2025-05 May', 'P1A', 'HL', 'TZ3', 21),
        ('2025-05 May', 'P2', 'HL', 'TZ3', 4),
        ('2025-05 May', 'P2', 'SL', 'TZ3', 2),
    ],
    'c4': [
        ('2026-05 May', 'P1A', 'HL', 'TZ2', 21),
        ('2026-05 May', 'P1A', 'HL', 'TZ1', 23),
        ('2026-05 May', 'P1A', 'HL', 'TZ3', 21),
        ('2025-11 November', 'P1A', 'HL', 'TZ1', 21),
        ('2025-11 November', 'P1A', 'HL', 'TZ3', 24),
        ('2025-05 May', 'P1A', 'HL', 'TZ1', 22),
    ],
    'd1': [
        ('2026-05 May', 'P1A', 'HL', 'TZ2', 24),
        ('2026-05 May', 'P1A', 'HL', 'TZ1', 25),
        ('2026-05 May', 'P1A', 'HL', 'TZ1', 26),
        ('2026-05 May', 'P1A', 'SL', 'TZ3', 17),
        ('2025-11 November', 'P2', 'HL', 'TZ1', 5),
        ('2026-05 May', 'P2', 'HL', 'TZ3', 9),
    ],
    'd3': [
        ('2026-05 May', 'P1A', 'HL', 'TZ3', 28),
        ('2025-11 November', 'P1A', 'HL', 'TZ1', 27),
        ('2025-11 November', 'P1A', 'HL', 'TZ1', 28),
        ('2025-11 November', 'P1A', 'HL', 'TZ3', 31),
        ('2026-05 May', 'P2', 'HL', 'TZ1', 7),
        ('2026-05 May', 'P2', 'SL', 'TZ2', 5),
    ],
    'e1': [
        ('2026-05 May', 'P1A', 'HL', 'TZ1', 32),
        ('2026-05 May', 'P1A', 'HL', 'TZ1', 33),
        ('2025-11 November', 'P1A', 'HL', 'TZ3', 34),
        ('2025-11 November', 'P1A', 'HL', 'TZ1', 33),
        ('2025-11 November', 'P2', 'HL', 'TZ3', 1),
        ('2026-05 May', 'P2', 'HL', 'TZ1', 3),
    ],
    'e2': [
        ('2026-05 May', 'P1A', 'HL', 'TZ2', 34),
        ('2026-05 May', 'P1A', 'HL', 'TZ1', 35),
        ('2025-11 November', 'P1A', 'HL', 'TZ1', 35),
        ('2025-05 May', 'P1A', 'HL', 'TZ1', 34),
        ('2025-05 May', 'P2', 'HL', 'TZ2', 5),
    ],
    'e3': [
        ('2026-05 May', 'P1A', 'HL', 'TZ2', 35),
        ('2026-05 May', 'P1A', 'HL', 'TZ2', 36),
        ('2026-05 May', 'P1A', 'HL', 'TZ1', 37),
        ('2026-05 May', 'P2', 'HL', 'TZ2', 7),
        ('2026-05 May', 'P2', 'SL', 'TZ2', 6),
    ],
    'c3': [
        ('2026-05 May', 'P1A', 'HL', 'TZ3', 19),
        ('2026-05 May', 'P1A', 'HL', 'TZ2', 20),
        ('2026-05 May', 'P1A', 'HL', 'TZ1', 21),
        ('2026-05 May', 'P1A', 'HL', 'TZ1', 22),
        ('2026-05 May', 'P2', 'HL', 'TZ3', 5),
        ('2025-11 November', 'P2', 'HL', 'TZ3', 7),
    ],
}


def collect():
    rows = []
    for sess in ['2026-05 May', '2025-11 November', '2025-05 May']:
        sd = BANK / sess
        if not sd.exists():
            continue
        for qf in sorted(sd.rglob('Q*.md')):
            txt = qf.read_text(encoding='utf-8', errors='ignore')
            m = re.search(r'^---\n(.*?)\n---', txt, re.S)
            if not m or '2025 大纲' not in m.group(1):
                continue
            fm = m.group(1)
            def g(k):
                mm = re.search(rf'^{k}:\s*(.*)$', fm, re.M)
                return mm.group(1).strip() if mm else ''
            body = txt.split('---', 2)[-1]
            body = re.sub(r'!\[.*?\]\(.*?\)', '', body)
            body = re.sub(r'^#.*$', '', body, flags=re.M)
            body = re.sub(r'^\s*\*\(.*?\)\*\s*', '', body)
            body = re.sub(r'\s+', ' ', body).strip()
            rows.append(dict(sess=sess, paper=g('paper'), level='HL' if 'HL' in g('spec') else 'SL',
                             tz=g('time_zone'), q=int(g('question')) if g('question').isdigit() else 0,
                             marks=int(g('marks')) if g('marks').isdigit() else 0,
                             answer=g('answer'), topic=g('topic'),
                             qmd=str(qf.relative_to(BANK)), snip=body[:210], body=body))
    return rows


def pick(rows, topics, inc, exc, counts):
    inc_re, exc_re = re.compile(inc, re.I), (re.compile(exc, re.I) if exc else None)
    cands = []
    for r in rows:
        if r['topic'] not in topics:
            continue
        text = r['snip']
        if not inc_re.search(text):
            continue
        if exc_re and exc_re.search(text):
            continue
        if not r['answer'] and r['paper'] == 'P1A':
            continue
        cands.append(r)
    order = {'2026-05 May': 0, '2025-11 November': 1, '2025-05 May': 2}
    out, seen = [], set()
    for paper, n in counts.items():
        sub = sorted([c for c in cands if c['paper'] == paper], key=lambda c: (order[c['sess']], c['level'], c['q']))
        got = 0
        for c in sub:
            # same paper+question number in another time zone or level is the same question
            key = (c['sess'], c['paper'], c['q'])
            if key in seen:
                continue
            # avoid near-duplicate stems (different TZ numbering)
            stem = re.sub(r'\W+', ' ', c['snip'].lower())[:50]
            if any(stem[:38] == x.get('_stem', '')[:38] for x in out):
                continue
            c2 = dict(c); c2['_stem'] = stem
            out.append(c2); seen.add(key); got += 1
            if got >= n:
                break
    for c in out:
        c.pop('_stem', None)
        c.pop('body', None)
    return out



def qp_rel_name(sess, paper, level, tz):
    """ASCII-safe filename inside papers/ for a question paper."""
    tag = f"{tz}" if tz else ""
    parts = [sess.split()[0], paper, level]
    if tag:
        parts.append(tag)
    return "_".join(parts) + ".pdf"

def build():
    rows = collect()
    data = {}
    for tid, (topics, inc, exc, counts) in RULES.items():
        if tid in OVERRIDES:
            by = {(r['sess'], r['paper'], r['level'], r['tz'], r['q']): r for r in rows}
            items = [dict(by[k]) for k in OVERRIDES[tid] if k in by]
        else:
            items = pick(rows, topics, inc, exc, counts)
        for it in items:
            qmd = BANK / it['qmd']
            qp = PAPERS / it['sess'] / (f"QP {it['paper']} {it['level']}" + (f" TZ{it['tz'].split('TZ')[-1]}" if it['tz'] else '') + (' November.pdf' if 'November' in it['sess'] else ' May.pdf'))
            it['qmd_rel'] = it['qmd']
            if qp.exists():
                safe = qp_rel_name(it['sess'], it['paper'], it['level'], it['tz'])
                dst = ROOT / 'papers' / safe
                dst.parent.mkdir(parents=True, exist_ok=True)
                if (not dst.exists()) or dst.stat().st_size != qp.stat().st_size:
                    shutil.copy2(qp, dst)
                it['qp_url'] = '../papers/' + safe
            else:
                it['qp_url'] = ''
            it.pop('qmd', None)
        data[tid] = items
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
    for tid, items in data.items():
        print(tid, len(items), [f"{i['sess'][:7]} {i['paper']} {i['level']} Q{i['q']} ({i['marks']}m)" for i in items])


def fragment(tid):
    data = json.loads(OUT.read_text(encoding='utf-8'))
    items = data.get(tid, [])
    out = []
    for it in items:
        sess_short = it['sess'].split(' ')[0]
        is_new = it['sess'] >= '2025-05'
        tz = (' ' + it['tz']) if it['tz'] else ''
        ans = f'<span class="ans">Ans {html.escape(it["answer"])}</span>' if it['answer'] else ''
        raw = it['snip']
        cut = raw[:150]
        if len(raw) > 150 and ' ' in cut:
            cut = cut[:cut.rfind(' ')]
        snip = html.escape(cut) + ('…' if len(raw) > 150 else '')
        link = it.get('qp_url') or '#'
        out.append(
            f'<a class="pp" href="{html.escape(link)}" target="_blank" rel="noopener">'
            f'<span class="sess{" new" if is_new else ""}">{sess_short}</span>'
            f'<span class="code">{html.escape(it["paper"])} {it["level"]}{html.escape(tz)} · Q{it["q"]}</span>'
            f'<span class="mk">{it["marks"]} mark{"s" if it["marks"] != 1 else ""}</span>{ans}'
            f'<span class="open">open paper ↗</span>'
            f'<span class="snip" style="flex:1 1 100%;font-size:12px;color:#667085;line-height:1.45">{snip}</span>'
            f'</a>')
    return '\n'.join(out)



def relink():
    """Rewrite absolute file:// PDF links in every topic page to the in-project ../papers/ copies."""
    data = json.loads(OUT.read_text(encoding='utf-8'))
    mapping = {}
    for items in data.values():
        for it in items:
            u = it.get('qp_url') or ''
            if u.startswith('../papers/'):
                mapping[u] = True
    # build absolute -> relative map from PAPERS folder
    abs_map = {}
    import urllib.parse
    for sess_dir in sorted(PAPERS.iterdir()):
        if not sess_dir.is_dir():
            continue
        for pdf in sess_dir.glob('*.pdf'):
            # parse "QP P1A HL TZ1 May.pdf"
            m = re.match(r'QP ([A-Z0-9]+) (SL|HL)(?: (TZ\d))?', pdf.name)
            if not m:
                continue
            paper, level, tz = m.group(1), m.group(2), m.group(3) or ''
            safe = qp_rel_name(sess_dir.name, paper, level, tz)
            abs_map['file://' + str(pdf)] = '../papers/' + safe
            abs_map['file://' + urllib.parse.quote(str(pdf))] = '../papers/' + safe
    n_pages = 0; n_links = 0
    for html_file in sorted((ROOT / 'topics').glob('*.html')):
        t = html_file.read_text(encoding='utf-8')
        orig = t
        for absu, rel in sorted(abs_map.items(), key=lambda kv: -len(kv[0])):
            if absu in t:
                n_links += t.count(absu); t = t.replace(absu, rel)
        # generic fallback: any remaining file:// .../_IB真题库/IB DP Physics/....pdf
        def repl(m):
            nonlocal n_links
            n_links += 1
            return '../papers/' + Path(m.group(0)).name
        if t != orig:
            html_file.write_text(t, encoding='utf-8'); n_pages += 1
    print('relinked pages', n_pages, 'links', n_links)

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'build'
    if cmd == 'build':
        build()
    elif cmd == 'fragment':
        print(fragment(sys.argv[2]))
    elif cmd == 'relink':
        relink()
    elif cmd == 'show':
        data = json.loads(OUT.read_text(encoding='utf-8'))
        for it in data.get(sys.argv[2], []):
            print(f"{it['sess']} {it['paper']} {it['level']} {it['tz']} Q{it['q']} [{it['marks']}m] ans={it['answer']} :: {it['snip'][:120]}")
