#!/usr/bin/env python3
"""Export data/bible_modern.json to machine-readable plain text:
  text/geneva-1560-modern-old-testament.md
  text/geneva-1560-modern-apocrypha.md
  text/geneva-1560-modern-new-testament.md
  text/geneva-1560-modern-complete.txt   (whole Bible, UTF-8 plain text)
  text/geneva-1560-modern.json           (books -> chapters -> verses + notes)
Note-marker handling mirrors scripts/render_typst.py (star xrefs placed at '*', drop-cap fix),
so the text matches the PDF. Illegible words are '[…]'.
"""
import json, re, collections, copy
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
GAP = '[…]'
SEC = {'OT': 'The Old Testament', 'AP': 'The Apocrypha', 'NT': 'The New Testament'}
SEC_FILE = {'OT': 'geneva-1560-modern-old-testament.md', 'AP': 'geneva-1560-modern-apocrypha.md', 'NT': 'geneva-1560-modern-new-testament.md'}
MARK = {'xref': '*', 'gloss': '†', 'topic': '‡'}
KIND_NAME = {'study': 'study note', 'xref': 'cross-reference', 'gloss': 'gloss', 'topic': 'margin heading'}

def note_mark(n):
    return n['mark'] if n['kind'] == 'study' and n['mark'] else MARK.get(n['kind'], '†')

def items_text(items, notes, used, star_xrefs=None):
    parts = []
    for x in items:
        if isinstance(x, str):
            x = x.replace('ꝰ', 'us').replace('ȳ', 'y')
            if star_xrefs is not None and '*' in x:
                segs = x.split('*'); buf = [segs[0]]
                for s in segs[1:]:
                    if star_xrefs:
                        n = notes[star_xrefs.pop(0)]
                        if not n.get('_placed'):
                            n['_placed'] = True; used.append(n)
                        buf.append('{%s}' % note_mark(n))
                    buf.append(s.lstrip())
                parts.append(''.join(buf))
            else:
                parts.append(x.replace('*', ''))
        elif 'gap' in x:
            parts.append(GAP)
        elif 'n' in x:
            n = notes.get(x['n'])
            if n is None or n.get('_placed'):
                continue
            n['_placed'] = True; used.append(n)
            parts.append('{%s}' % note_mark(n))
    return re.sub(r'\s+', ' ', ''.join(parts)).strip()

def note_text(n):
    t = ''.join(x if isinstance(x, str) else GAP for x in n['items']).replace('ꝰ', 'us').replace('ȳ', 'y')
    return re.sub(r'\s+', ' ', t).strip()

def fix_dropcap(s):
    return re.sub(r'^(\s*)([A-Z])([A-Z]+)\b', lambda m: m.group(1) + m.group(2) + m.group(3).lower(), s, count=1)

def build_chapter(b, ch):
    notes = {n['id']: n for n in ch['notes']}
    used = []; verse_of = {}
    c = ch['n']
    if b['id'] == 'PSA': title = f'Psalm {c}'
    elif len(b['chapters']) == 1: title = b['name']
    else: title = f'Chapter {c}'
    out = {'title': title, 'summary': items_text(ch['summary'], notes, used) if ch['summary'] else None, 'blocks': []}
    titles = collections.defaultdict(list)
    for t in ch['titles']: titles[t['before']].append(t)
    for idx, v in enumerate(ch['verses']):
        for t in titles.get(idx, []):
            s = items_text(t['items'], notes, used)
            if s: out['blocks'].append({'type': 'title', 'text': s})
        xr = [x['n'] for x in v['items'] if isinstance(x, dict) and 'n' in x and notes.get(x['n'], {}).get('kind') == 'xref']
        stars = sum(x.count('*') for x in v['items'] if isinstance(x, str))
        star_x = list(xr) if stars == len(xr) and stars > 0 else None
        before = len(used)
        items = [x for x in v['items'] if not (isinstance(x, dict) and 'n' in x and x['n'] in xr)] if star_x is not None else v['items']
        s = items_text(items, notes, used, star_x)
        if idx == 0: s = fix_dropcap(s)
        for n in used[before:]: verse_of[n['id']] = v['n']
        out['blocks'].append({'type': 'verse', 'n': v['n'], 'text': s})
    for t in titles.get(len(ch['verses']), []):
        s = items_text(t['items'], notes, used)
        if s: out['blocks'].append({'type': 'title', 'text': s})
    for e in ch['extra']:
        s = items_text(e, notes, used)
        if s: out['blocks'].append({'type': 'extra', 'text': s})
    for n in ch['notes']:
        if not n.get('_placed'):
            n['_placed'] = True; used.append(n); n['_noanchor'] = True
    out['notes'] = [{'mark': note_mark(n), 'kind': n['kind'], 'verse': verse_of.get(n['id'], ''), 'text': note_text(n)} for n in used]
    return out

def build_book(b):
    notes = {n['id']: n for n in b['front_notes']}
    used = []
    bk = {'id': b['id'], 'name': b['name'], 'section': b['section'],
          'original_heading': items_text(b['head'] or [], notes, used),
          'argument': [items_text(p, notes, used) for p in b['argument']],
          'front_notes': [], 'chapters': []}
    for n in b['front_notes']:
        if not n.get('_placed'):
            used.append(n); n['_placed'] = True
    bk['front_notes'] = [{'mark': note_mark(n), 'kind': n['kind'], 'verse': '', 'text': note_text(n)} for n in used]
    for ch in b['chapters']:
        c = build_chapter(b, ch); c['n'] = ch['n']; bk['chapters'].append(c)
    return bk

def build_preface(f, title):
    notes = {n['id']: n for n in f['notes']}; used = []
    paras = []
    for p in f['paras']:
        s = items_text(p['items'], notes, used)
        if s: paras.append({'tag': p['tag'], 'text': s})
    return {'title': title, 'paragraphs': paras,
            'notes': [{'mark': note_mark(n), 'kind': n['kind'], 'text': note_text(n)} for n in used]}

# ---------- writers ----------
def md_notes(lines, notes, head='#### Notes'):
    if not notes: return
    lines.append(head); lines.append('')
    for n in notes:
        loc = f" v.{n['verse']}" if n.get('verse') else ''
        lines.append(f"- **{{{n['mark']}}}**{loc} [{KIND_NAME[n['kind']]}] {n['text']}")
    lines.append('')

def write_md(prefaces, books, sec):
    L = []
    if sec == 'PRE':
        L += ['# Geneva Bible (1560), Modern Spelling Edition – Prefaces', '']
        for p in prefaces:
            L += [f"## {p['title']}", '']
            for para in p['paragraphs']:
                L += [(f"**{para['text']}**" if para['tag'] == 'head' else para['text']), '']
            md_notes(L, p['notes'], '### Notes')
        return '\n'.join(L)
    L += [f'# Geneva Bible (1560), Modern Spelling Edition – {SEC[sec]}', '']
    L += ['Verse lines have the form `Book Chapter:Verse text`. Note markers in the text are shown in curly brackets, e.g. `{a}` study note, `{*}` cross-reference, `{†}` gloss, `{‡}` margin heading; the notes follow each chapter. `[…]` marks a word the transcribers could not read.', '']
    for b in books:
        L += [f"## {b['name']}", '']
        if b['original_heading']: L += [f"*{b['original_heading']}*", '']
        if b['argument']:
            L += ['### The Argument', '']
            for p in b['argument']: L += [p, '']
        md_notes(L, b['front_notes'], '#### Notes on the heading and argument')
        for c in b['chapters']:
            lab = f"Psalm {c['n']}" if b['id'] == 'PSA' else f"Chapter {c['n']}"
            L += [f"### {b['name']} – {lab}", '']
            if c['summary']: L += [f"*{c['summary']}*", '']
            for blk in c['blocks']:
                if blk['type'] == 'verse':
                    L.append(f"{b['name']} {c['n']}:{blk['n']} {blk['text']}")
                else:
                    L += ['', f"_{blk['text']}_", '']
            L.append('')
            md_notes(L, c['notes'])
    return '\n'.join(L)

def write_txt(prefaces, books):
    L = ['THE GENEVA BIBLE (1560) – MODERN SPELLING EDITION', 'With the Apocrypha, the book arguments, chapter summaries, marginal notes and cross-references.', '',
         'Conventions: note markers in the text are shown in curly brackets: {a}, {b} ... study notes; {*} cross-references;',
         '{†} glosses ("Or," alternative readings); {‡} margin headings. The notes follow each chapter.',
         '[…] marks a word the EEBO-TCP transcribers could not read in the surviving copy.',
         'Verse lines have the form: Book Chapter:Verse text', '']
    cur = None
    for p in prefaces:
        L += ['=' * 70, p['title'].upper(), '=' * 70, '']
        for para in p['paragraphs']: L += [para['text'], '']
        for n in p['notes']: L.append(f"    {{{n['mark']}}} {n['text']}")
        L.append('')
    for b in books:
        if b['section'] != cur:
            cur = b['section']; L += ['#' * 70, SEC[cur].upper(), '#' * 70, '']
        L += ['=' * 70, b['name'].upper(), '=' * 70]
        if b['original_heading']: L.append(b['original_heading'])
        L.append('')
        if b['argument']:
            L += ['THE ARGUMENT', '']
            for p in b['argument']: L += [p, '']
        for n in b['front_notes']: L.append(f"    {{{n['mark']}}} {n['text']}")
        for c in b['chapters']:
            lab = f"PSALM {c['n']}" if b['id'] == 'PSA' else f"CHAPTER {c['n']}"
            L += ['-' * 70, f"{b['name'].upper()} – {lab}", '-' * 70, '']
            if c['summary']: L += [c['summary'], '']
            for blk in c['blocks']:
                if blk['type'] == 'verse':
                    L.append(f"{b['name']} {c['n']}:{blk['n']} {blk['text']}")
                else:
                    L.append(blk['text'])
            if c['notes']:
                L += ['', 'Notes:']
                for n in c['notes']:
                    loc = f" v.{n['verse']}" if n['verse'] else ''
                    L.append(f"  {{{n['mark']}}}{loc} {n['text']}")
            L.append('')
    return '\n'.join(L) + '\n'

def main():
    data = json.load(open(ROOT / 'data/bible_modern.json'))
    data = copy.deepcopy(data)
    books = [build_book(b) for b in data['books']]
    prefaces = [build_preface(data['front'][k], t) for k, t in (('letter', 'To Queen Elizabeth'), ('to_the_reader', 'To the Reader')) if k in data['front']]
    outdir = ROOT / 'publish' / 'text'
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / 'geneva-1560-modern-prefaces.md').write_text(write_md(prefaces, books, 'PRE'))
    for sec in ('OT', 'AP', 'NT'):
        (outdir / SEC_FILE[sec]).write_text(write_md(prefaces, [b for b in books if b['section'] == sec], sec))
    (outdir / 'geneva-1560-modern-complete.txt').write_text(write_txt(prefaces, books))
    j = {'title': 'Geneva Bible (1560), Modern Spelling Edition',
         'source': 'EEBO-TCP A10675 (STC 2093), CC0 1.0',
         'license': 'CC0 1.0',
         'conventions': {'illegible_word': '[…]', 'note_markers': {'{a}': 'study note (letters a–z)', '{*}': 'cross-reference', '{†}': 'gloss, chiefly "Or," alternative readings', '{‡}': 'margin heading'},
                         'chapter_numbering': '1560 numbering; Rest of Esther chapters 11–16; Prayer of Manasseh is one unnumbered block shown as verse 1'},
         'prefaces': prefaces, 'books': books}
    (outdir / 'geneva-1560-modern.json').write_text(json.dumps(j, ensure_ascii=False, indent=1))
    for f in sorted(outdir.iterdir()): print(f.name, f.stat().st_size)

if __name__ == '__main__':
    main()
