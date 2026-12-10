#!/usr/bin/env python3
"""Validate publish/text exports against the PDF source data (data/bible_modern.json)
and against the PDF text layer; check counts, sizes and limits."""
import json, re, random, subprocess, hashlib, collections, difflib
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
T = ROOT / 'publish' / 'text'
GAP = '[…]'
rep = []

def clean(s):
    s = s.replace('\xad', '').replace('’', "'").replace('“', '"').replace('”', '"')
    s = re.sub(r'\{[^}]{1,2}\}', '', s)          # note markers in exports
    s = re.sub(r'[*†‡]', '', s)                   # note markers in PDF text
    s = re.sub(r'\s+', ' ', s)
    s = re.sub(r'\s+([,.;:?!])', r'\1', s)
    return s.strip()

j = json.load(open(T / 'geneva-1560-modern.json'))
d = json.load(open(ROOT / 'data/bible_modern.json'))
rep.append(f"JSON parses OK: {len(j['books'])} books, {sum(len(b['chapters']) for b in j['books'])} chapters, "
           f"{sum(len(c['blocks']) and sum(1 for x in c['blocks'] if x['type']=='verse') for b in j['books'] for c in b['chapters'])} verses, "
           f"{sum(len(c['notes']) for b in j['books'] for c in b['chapters']) + sum(len(b['front_notes']) for b in j['books'])} notes")

# 1) export verse text vs modern source (ignore markers/gap tokens)
mism = 0; total = 0
samples = []
for bs, bm in zip(d['books'], j['books']):
    for cs, cm in zip(bs['chapters'], bm['chapters']):
        ev = [x for x in cm['blocks'] if x['type'] == 'verse']
        for vs, vm in zip(cs['verses'], ev):
            total += 1
            src = ''.join(x if isinstance(x, str) else (GAP if 'gap' in x else '') for x in vs['items'])
            a = clean(src).replace('*', ''); b = clean(vm['text'])
            # drop-cap fix
            a2 = re.sub(r'^(\s*)([A-Z])([A-Z]+)\b', lambda m: m.group(1) + m.group(2) + m.group(3).lower(), a, count=1)
            if a2 != b and cs['verses'].index(vs) == 0:
                a = a2
            if clean(a) != b:
                mism += 1
                if len(samples) < 5: samples.append((bs['name'], cs['n'], vs['n'], a[:120], b[:120]))
rep.append(f'verses compared export vs source data: {total}, mismatches: {mism}')
for s in samples: rep.append('   ' + ' | '.join(map(str, s)))

# 2) md and txt contain every exported verse line
vlines = []
for b in j['books']:
    for c in b['chapters']:
        for x in c['blocks']:
            if x['type'] == 'verse':
                vlines.append((b['section'], f"{b['name']} {c['n']}:{x['n']} {x['text']}"))
random.seed(1560)
sample = random.sample(vlines, 60)
md = {s: (T / f).read_text() for s, f in (('OT', 'geneva-1560-modern-old-testament.md'), ('AP', 'geneva-1560-modern-apocrypha.md'), ('NT', 'geneva-1560-modern-new-testament.md'))}
txt = (T / 'geneva-1560-modern-complete.txt').read_text()
pre = (T / 'geneva-1560-modern-prefaces.md').read_text()
ok_md = sum(1 for s, l in sample if ('\n' + l + '\n') in ('\n' + md[s] + '\n'))
ok_txt = sum(1 for s, l in sample if ('\n' + l + '\n') in ('\n' + txt + '\n'))
rep.append(f'60 random verse lines: found verbatim in section .md {ok_md}/60, in complete .txt {ok_txt}/60')
allmd = sum(1 for s, l in vlines if l in md[s]); alltxt = sum(1 for s, l in vlines if l in txt)
rep.append(f'all {len(vlines)} verse lines present: .md {allmd}, .txt {alltxt}; prefaces md chars {len(pre)}')

# 3) export vs PDF text layer, by book page ranges
pdf = ROOT / 'Geneva-Bible-1560.pdf'
import pymupdf
doc = pymupdf.open(pdf)
toc = [(t[1], t[2]) for t in doc.get_toc() if t[0] == 2]
starts = {n: p for n, p in toc}
pages_txt = [p.get_text() for p in doc]
book_names = [b['name'] for b in j['books']]
ranges = {}
ordered = [n for n, p in toc]
for i, (n, p) in enumerate(toc):
    end = toc[i + 1][1] - 1 if i + 1 < len(toc) else doc.page_count
    ranges[n] = (p, end)
rng = random.Random(42)
books_pick = ['Genesis', 'Psalms', 'Isaiah', 'Tobit', 'The Wisdom of Solomon', '1 Maccabees', 'John', 'Romans', 'Revelation']
tot_ratio = []
for bn in books_pick:
    b = next(x for x in j['books'] if x['name'] == bn)
    p0, p1 = ranges[bn]
    pdf_t = ' '.join(pages_txt[p0 - 1:p1])
    pdf_t = pdf_t.replace('\xad', '')
    # remove running headers / page numbers lines
    pdf_words = clean(pdf_t).split()
    exp = []
    for c in b['chapters']:
        for x in c['blocks']:
            if x['type'] == 'verse': exp.append(x['text'])
    exp_words = clean(' '.join(exp)).split()
    sm = difflib.SequenceMatcher(None, pdf_words, exp_words, autojunk=False)
    matched = sum(bl.size for bl in sm.get_matching_blocks())
    ratio = matched / max(1, len(exp_words))
    tot_ratio.append(ratio)
    rep.append(f'PDF text vs export, {bn}: export words {len(exp_words)}, matched in PDF {matched} ({ratio:.2%})')
out = '\n'.join(rep)
print(out)
(ROOT / 'publish' / 'validation.txt').write_text(out + '\n')
