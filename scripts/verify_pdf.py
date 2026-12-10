#!/usr/bin/env python3
"""Verify the PDF: pages, fonts, outline coverage, internal links both directions, sample renders."""
import sys, subprocess, json, random, re
import pymupdf
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
pdf = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / 'Geneva-Bible-1560-modern-spelling.pdf')
out = []
info = subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout
out.append(info)
fonts = subprocess.run(['pdffonts', pdf], capture_output=True, text=True).stdout
out.append(fonts)
d = pymupdf.open(pdf)
toc = d.get_toc()
data = json.load(open(ROOT / 'data/bible_modern.json'))
names = [b['name'] for b in data['books']]
lvl2 = [t[1] for t in toc if t[0] == 2]
missing = [n for n in names if n not in lvl2]
out.append(f'outline entries: {len(toc)}; level1: {[t[1] for t in toc if t[0]==1]}')
out.append(f'books in outline: {len(lvl2)} / {len(names)}; missing: {missing}')
out.append(f'chapter bookmarks (level 3): {sum(1 for t in toc if t[0]==3)}')
# links
random.seed(7)
pages = random.sample(range(20, d.page_count), 40)
ok = bad = back_ok = back_bad = 0
examples = []
for pno in pages:
    page = d[pno]
    for ln in page.get_links():
        if ln.get('kind') != pymupdf.LINK_GOTO: continue
        tgt = ln['page']
        if not (0 <= tgt < d.page_count): bad += 1; continue
        ok += 1
        # find a link on the target page that points back to this page (note <-> marker)
        backs = [l for l in d[tgt].get_links() if l.get('kind') == pymupdf.LINK_GOTO and l['page'] == pno]
        if tgt != pno:
            if backs: back_ok += 1
            else: back_bad += 1
        if len(examples) < 6 and tgt != pno:
            txt = page.get_textbox(ln['from']).strip()
            examples.append(f'p{pno+1} marker "{txt}" -> p{tgt+1}; back-links on p{tgt+1} to p{pno+1}: {len(backs)}')
out.append(f'sampled 40 pages: {ok} internal links valid, {bad} broken; cross-page links with return link: {back_ok}, without: {back_bad}')
out += examples
# TOC links on contents pages
cp = [i for i in range(10) if 'Contents' in d[i].get_text()]
if cp:
    lk = [l for i in range(cp[0], cp[0] + 6) for l in d[i].get_links() if l.get('kind') == pymupdf.LINK_GOTO]
    out.append(f'contents pages start p{cp[0]+1}; links on first 6 contents pages: {len(lk)}')
rep = '\n'.join(out)
(ROOT / 'reports/pdf_verification.txt').write_text(rep)
print(rep)
