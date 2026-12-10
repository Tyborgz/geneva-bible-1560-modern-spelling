#!/usr/bin/env python3
"""Derive a 1560 -> modern spelling dictionary.
1) deterministic rules (accents, vv->w, u/v, i/j, macron expansion)  [see lexicon.py / modernize.py]
2) alignment of each 1560 verse against the KJV (modern 1769 spelling) to learn word-level
   spelling equivalents (sonne->son, shulde->should, beleue->believe ...)
Writes data/dict_aligned.tsv  (base_form, modern, count, total, share)
"""
import json, re, collections, difflib, glob
from pathlib import Path
from lexicon import load, strip_accents, uv_ij, MAC, ROOT

kjv, kjv_cased, BIB, DWYL = load()

def kjv_verses():
    out = {}
    for f in glob.glob(str(ROOT / 'source/kjv/*.usfm')):
        bid = None; c = None
        for line in open(f, encoding='utf-8'):
            m = re.match(r'\\id (\w+)', line)
            if m: bid = m.group(1); continue
            m = re.match(r'\\c (\d+)', line)
            if m: c = int(m.group(1)); continue
            for m in re.finditer(r'\\v (\d+)\S* (.*?)(?=\\v |$)', line):
                t = re.sub(r'\\\+?w ([^|\\]*)\|[^\\]*\\\+?w\*', r'\1', m.group(2))
                t = re.sub(r'\\f .*?\\f\*', ' ', t); t = re.sub(r'\\[a-z0-9]+\*?', ' ', t)
                out[(bid, c, int(m.group(1)))] = [w.lower() for w in re.findall(r"[A-Za-z]+", t)]
    return out

def sk(w):
    w = re.sub(r'(.)\1+', r'\1', w)
    s = w[0] + re.sub('[aeiouyw]', '', w[1:]) if w else w
    s = s.replace('j', 'i').replace('v', 'u').replace('ck', 'k').replace('gh', '').replace('c', 'k')
    return re.sub(r'(.)\1+', r'\1', s)

def base_variants(tok):
    """lowercase 1560 token -> list of base forms (macron alternatives)."""
    w = strip_accents(tok.lower()).replace('vv', 'w')
    if MAC not in w:
        return [uv_ij(w)]
    # expand each macron: insert m/n, or drop (accent use, e.g. Salomōn, Pharaōh)
    outs = ['']
    for i, ch in enumerate(w):
        if ch == MAC:
            nxt = w[i+1] if i + 1 < len(w) else ''
            ins = 'm' if nxt in ('b', 'p', 'm') else 'n'
            new = []
            for o in outs:
                new.append(o + ins)
                if nxt in ('n', 'm', 'h'):
                    new.append(o)
                if nxt == '':
                    new.append(o + ('m' if ins == 'n' else 'n'))
            outs = new
        else:
            outs = [o + ch for o in outs]
    return list(dict.fromkeys(uv_ij(o) for o in outs))

def main():
    data = json.load(open(ROOT / 'data/bible_raw.json'))
    kv = kjv_verses()
    pairs = collections.defaultdict(collections.Counter)
    seen = collections.Counter()
    for b in data['books']:
        for ch in b['chapters']:
            for v in ch['verses']:
                try: vn = int(v['n'])
                except: continue
                k = kv.get((b['id'], ch['n'], vn))
                if not k: continue
                text = ''.join(x for x in v['items'] if isinstance(x, str))
                toks = re.findall(r"[A-Za-zÀ-ÿŕ\u0304]+", text)
                g = [base_variants(t)[0] for t in toks]
                for x in g: seen[x] += 1
                sm = difflib.SequenceMatcher(None, [sk(x) for x in g], [sk(x) for x in k], autojunk=False)
                for blk in sm.get_matching_blocks():
                    for i in range(blk.size):
                        a, bb = g[blk.a + i], k[blk.b + i]
                        pairs[a][bb] += 1
                # also replace-blocks of equal length with high char similarity
                for op, i1, i2, j1, j2 in sm.get_opcodes():
                    if op == 'replace' and i2 - i1 == j2 - j1:
                        for a, bb in zip(g[i1:i2], k[j1:j2]):
                            if difflib.SequenceMatcher(None, a, bb).ratio() >= 0.75:
                                pairs[a][bb] += 1
    rows = []
    for a, cnt in pairs.items():
        tot = sum(cnt.values())
        best, n = cnt.most_common(1)[0]
        rows.append((a, best, n, tot, n / tot))
    rows.sort(key=lambda r: -r[3])
    with open(ROOT / 'data/dict_aligned.tsv', 'w') as f:
        f.write('base\tkjv\tcount\ttotal\tshare\n')
        for r in rows:
            f.write(f'{r[0]}\t{r[1]}\t{r[2]}\t{r[3]}\t{r[4]:.2f}\n')
    print(len(rows), 'aligned types')

if __name__ == '__main__':
    main()
