#!/usr/bin/env python3
"""Render data/bible_modern.json to Typst source and compile the phone-sized PDF.
Usage: render_typst.py [--books GEN,MAT] [--out file.pdf]
"""
import json, re, sys, time, argparse, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

def esc(s):
    s = s.replace('ꝰ', 'us').replace('ȳ', 'y')
    s = re.sub(r'([\\*_`$#<>@\[\]~/=+\-"\'])', r'\\\1', s)
    return s

def sesc(s):
    return s.replace('\\', '\\\\').replace('"', '\\"')

SEC_NAMES = {'OT': 'The Old Testament', 'AP': 'The Apocrypha', 'NT': 'The New Testament'}
MARK = {'xref': '*', 'gloss': '†', 'topic': '‡'}

class R:
    def __init__(self):
        self.out = []
        self.uid = 0
    def w(self, s): self.out.append(s)

def note_mark(n):
    return n['mark'] if n['kind'] == 'study' and n['mark'] else MARK.get(n['kind'], '†')

def items_to_typ(items, notes_by_id, prefix, used, star_xrefs=None):
    """items -> typst markup. Notes become linked superscript markers."""
    parts = []
    for x in items:
        if isinstance(x, str):
            if star_xrefs is not None and '*' in x:
                segs = x.split('*')
                buf = [esc(segs[0])]
                for sgm in segs[1:]:
                    if star_xrefs:
                        nid = star_xrefs.pop(0)
                        buf.append(anchor(notes_by_id[nid], prefix, used))
                    buf.append(esc(sgm.lstrip()))
                parts.append(''.join(buf))
            else:
                parts.append(esc(x.replace('*', '')))
        elif 'gap' in x:
            parts.append('#gp;')
        elif 'n' in x:
            n = notes_by_id.get(x['n'])
            if n is None or n.get('_placed'):
                continue
            parts.append(anchor(n, prefix, used))
    s = re.sub(r'\s+', ' ', ''.join(parts)).strip()
    return re.sub(r'^(\d+)\.', r'\1\\.', s)

def anchor(n, prefix, used):
    n['_placed'] = True
    used.append(n)
    i = n['id']
    m = note_mark(n)
    return f'#metadata(none)<a{i}>#mk("{m}", <n{i}>);'

def notes_block(r, used, verse_of):
    if not used: return
    r.w('#notes-head()\n')
    for n in used:
        i = n['id']
        txt = ''.join(esc(x) if isinstance(x, str) else '#gp;' for x in n['items'])
        txt = re.sub(r'\s+', ' ', txt).strip()
        txt = re.sub(r'^(\d+)\.', r'\1\\.', txt)
        v = verse_of.get(i, '')
        back = 'none' if n.get('_noanchor') else f'<a{i}>'
        r.w(f'#nt("{note_mark(n)}", "{v}", {back}, [#metadata(none)<n{i}>])[{txt}]\n')

def fix_dropcap(s):
    # 'IN the beginning' -> 'In the beginning' (1560 large initial + capitals)
    return re.sub(r'^(\s*)([A-Z])([A-Z]+)\b', lambda m: m.group(1) + m.group(2) + m.group(3).lower() if len(m.group(3)) >= 1 else m.group(0), s, count=1)

def render_chapter(r, b, ch, single):
    notes = {n['id']: n for n in ch['notes']}
    used = []; verse_of = {}
    bid = b['id']; c = ch['n']
    label = f'c-{bid}-{c}'
    if bid == 'PSA': title = f'Psalm {c}'
    elif single: title = b['name']
    else: title = f'Chapter {c}'
    r.w(f'#chap("{sesc(b["name"])}", {c}, "{title}", [#metadata(none)<{label}>], single: {"true" if single else "false"})\n')
    if ch['summary']:
        s = items_to_typ(ch['summary'], notes, bid, used)
        if s: r.w(f'#summ[{s}]\n')
    titles = collections.defaultdict(list)
    for t in ch['titles']: titles[t['before']].append(t)
    for idx, v in enumerate(ch['verses']):
        for t in titles.get(idx, []):
            s = items_to_typ(t['items'], notes, bid, used)
            if s: r.w(f'#ptitle[{s}]\n')
        # star positions -> cross reference notes
        xr = [x['n'] for x in v['items'] if isinstance(x, dict) and 'n' in x and notes.get(x['n'], {}).get('kind') == 'xref']
        stars = sum(x.count('*') for x in v['items'] if isinstance(x, str))
        star_x = list(xr) if stars == len(xr) and stars > 0 else None
        before = len(used)
        if star_x is not None:
            # place xrefs at the stars, other notes where they are
            items = [x for x in v['items'] if not (isinstance(x, dict) and 'n' in x and x['n'] in xr)]
        else:
            items = v['items']
        s = items_to_typ(items, notes, bid, used, star_x)
        if idx == 0: s = fix_dropcap(s)
        for n in used[before:]: verse_of[n['id']] = v['n']
        r.w(f'#vs("{v["n"]}")[{s}]\n')
    for t in titles.get(len(ch['verses']), []):
        s = items_to_typ(t['items'], notes, bid, used)
        if s: r.w(f'#ptitle[{s}]\n')
    for e in ch['extra']:
        s = items_to_typ(e, notes, bid, used)
        if s: r.w(f'#extra[{s}]\n')
    # any notes never placed (anchor lost) -> still listed
    for n in ch['notes']:
        if not n.get('_placed'):
            used.append(n); n['_placed'] = True; n['_noanchor'] = True
    notes_block(r, used, verse_of)

def render_book(r, b):
    notes = {n['id']: n for n in b['front_notes']}
    used = []
    r.w(f'#book("{sesc(b["name"])}", [#metadata(none)<b-{b["id"]}>])\n')
    head = items_to_typ(b['head'], notes, b['id'], used)
    if head: r.w(f'#btitle[{head}]\n')
    if b['argument']:
        r.w('#arghead()\n')
        for p in b['argument']:
            s = items_to_typ(p, notes, b['id'], used)
            if s: r.w(f'#argp[{s}]\n')
    if used:
        notes_block(r, used, {})
    single = len(b['chapters']) == 1
    for ch in b['chapters']:
        render_chapter(r, b, ch, single)

def count_gaps(data):
    def g(items): return sum(1 for x in items if isinstance(x, dict) and 'gap' in x)
    vt = nt = st = 0
    for b in data['books']:
        st += sum(g(p) for p in b['argument']) + g(b['head'] or [])
        nt += sum(g(n['items']) for n in b['front_notes'])
        for ch in b['chapters']:
            st += g(ch['summary'] or []) + sum(g(t['items']) for t in ch['titles'])
            vt += sum(g(v['items']) for v in ch['verses'])
            nt += sum(g(n['items']) for n in ch['notes'])
    return vt, st, nt

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--books'); ap.add_argument('--out', default=str(ROOT / 'Geneva-Bible-1560-modern-spelling.pdf'))
    ap.add_argument('--no-compile', action='store_true')
    a = ap.parse_args()
    data = json.load(open(ROOT / 'data/bible_modern.json'))
    books = data['books']
    if a.books:
        keep = a.books.split(','); books = [b for b in books if b['id'] in keep]
    vt, st, nt = count_gaps(data)
    nnotes = sum(len(c['notes']) for b in data['books'] for c in b['chapters']) + sum(len(b['front_notes']) for b in data['books'])
    nverses = sum(len(c['verses']) for b in data['books'] for c in b['chapters'])
    r = R()
    r.w((ROOT / 'scripts/template.typ').read_text())
    r.w(f'#title-page()\n#note-page(vgaps: "{vt:,}", sgaps: "{st:,}", ngaps: "{nt:,}", notes: "{nnotes:,}", verses: "{nverses:,}")\n')
    # contents
    r.w('#contents-start()\n')
    for sec in ('OT', 'AP', 'NT'):
        sb = [b for b in books if b['section'] == sec]
        if not sb: continue
        r.w(f'#toc-sec("{SEC_NAMES[sec]}", <s-{sec}>)\n')
        if sec == 'AP' and any(b['id'] == 'MAN' for b in books):
            r.w('#toc-note[The Prayer of Manasseh, marked “apocryphal” in 1560, is printed after 2 Chronicles as in the original: #link(<b-MAN>)[go to it].]\n')
        for b in sb:
            chs = ' '.join(f'#link(<c-{b["id"]}-{c["n"]}>)[{c["n"]}]' for c in b['chapters'])
            r.w(f'#toc-book("{sesc(b["name"])}", <b-{b["id"]}>)[{chs}]\n')
    r.w('#toc-sec("Prefaces of 1560", <s-PRE>)\n')
    # prefaces
    r.w('#section("Prefaces of 1560", [#metadata(none)<s-PRE>])\n')
    for key, title in (('letter', 'To Queen Elizabeth'), ('to_the_reader', 'To the Reader')):
        f = data['front'].get(key)
        if not f: continue
        r.w(f'#preface("{title}")\n')
        notes = {n['id']: n for n in f['notes']}; used = []
        for p in f['paras']:
            s = items_to_typ(p['items'], notes, 'PRE', used)
            if s: r.w(('#prefhead' if p['tag'] == 'head' else '#prefp') + f'[{s}]\n')
        notes_block(r, used, {})
    cur = None
    for b in books:
        if b['section'] != cur:
            cur = b['section']
            r.w(f'#section("{SEC_NAMES[cur]}", [#metadata(none)<s-{cur}>])\n')
        render_book(r, b)
    src = ''.join(r.out)
    typ = ROOT / 'typst' / ('bible.typ' if not a.books else 'sample.typ')
    typ.parent.mkdir(exist_ok=True)
    typ.write_text(src)
    print('typst source', typ, f'{len(src)/1e6:.1f} MB')
    if a.no_compile: return
    import typst
    t0 = time.time()
    typst.compile(str(typ), output=a.out, font_paths=['/usr/share/fonts/truetype/liberation'], root=str(ROOT))
    print('compiled in', round(time.time() - t0), 's ->', a.out)

if __name__ == '__main__':
    main()
