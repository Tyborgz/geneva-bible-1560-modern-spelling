#!/usr/bin/env python3
"""Compare parsed 1560 chapters/verses to KJV (eBible eng-kjv USFM, incl. Apocrypha).
Writes reports/versification.md and prints a summary."""
import json, re, glob, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
kjv = collections.defaultdict(lambda: collections.defaultdict(set))
for f in glob.glob(str(ROOT/'source/kjv/*.usfm')):
    bid = None; c = None
    for line in open(f, encoding='utf-8'):
        m = re.match(r'\\id (\w+)', line)
        if m: bid = m.group(1)
        m = re.match(r'\\c (\d+)', line)
        if m: c = int(m.group(1))
        for m in re.finditer(r'\\v (\d+)(?:-(\d+))?', line):
            a = int(m.group(1)); b = int(m.group(2) or a)
            for v in range(a, b+1): kjv[bid][c].add(v)
data = json.load(open(ROOT/'data/bible_raw.json'))
lines = ['# Versification check: 1560 Geneva (TCP A10675) vs KJV (eBible eng-kjv)\n']
tot = collections.Counter()
for b in data['books']:
    bid = b['id']; k = kjv.get(bid)
    gv = sum(len(c['verses']) for c in b['chapters'])
    kv = sum(len(v) for v in k.values()) if k else 0
    tot['g'] += gv; tot['k'] += kv
    issues = []
    if k:
        if len(b['chapters']) != len(k):
            issues.append(f"chapters {len(b['chapters'])} vs KJV {len(k)}")
        for ch in b['chapters']:
            nums = []
            for v in ch['verses']:
                try: nums.append(int(re.match(r'\d+', v['n']).group()))
                except Exception: nums.append(None)
            dup = [n for n, c in collections.Counter(nums).items() if c > 1]
            kset = k.get(ch['n'], set())
            missing = sorted(kset - set(nums)); extra = sorted(set(n for n in nums if n) - kset)
            if dup or missing or extra:
                s = f"ch {ch['n']}:"
                if missing: s += f" missing {missing}"
                if extra: s += f" extra {extra}"
                if dup: s += f" duplicate {dup}"
                issues.append(s)
    lines.append(f"## {b['name']} ({bid}) — chapters {len(b['chapters'])}, verses {gv} (KJV {kv})")
    lines += ['- ' + i for i in issues] or ['- OK']
    lines.append('')
lines.insert(1, f"Total verses 1560: {tot['g']}  KJV: {tot['k']}\n")
(ROOT/'reports').mkdir(exist_ok=True)
(ROOT/'reports/versification.md').write_text('\n'.join(lines))
print('\n'.join(l for l in lines if l.startswith(('##','- ch','- chap','Total')) and 'OK' not in l)[:12000])

# ---- chapter length check (detect missing text, independent of verse division) ----
kw = collections.defaultdict(lambda: collections.Counter())
for f in glob.glob(str(ROOT/'source/kjv/*.usfm')):
    bid = None; c = None
    for line in open(f, encoding='utf-8'):
        m = re.match(r'\\id (\w+)', line)
        if m: bid = m.group(1)
        m = re.match(r'\\c (\d+)', line)
        if m: c = int(m.group(1)); continue
        if line.startswith('\\v ') or line.startswith('\\q') or line.startswith('\\p') or line.startswith('\\m'):
            t = re.sub(r"\\\+?w ([^|\\]*)\|[^\\]*\\\+?w\*", r"\1", line)
            t = re.sub(r'\\f .*?\\f\*', '', t)
            t = re.sub(r'\\[a-z0-9]+\*?', ' ', t)
            t = re.sub(r'^\s*\d+', '', t.strip())
            kw[bid][c] += len(t.split())
out = ['\n# Chapter length check (1560 words / KJV words), flagged if < 0.85 or > 1.2\n']
flag = 0
for b in data['books']:
    for ch in b['chapters']:
        gw = sum(len(''.join(x for x in v['items'] if isinstance(x, str)).split()) + sum(1 for x in v['items'] if isinstance(x, dict) and 'gap' in x) for v in ch['verses'])
        k = kw.get(b['id'], {}).get(ch['n'])
        if k and (gw / k < 0.85 or gw / k > 1.2):
            out.append(f"- {b['id']} {ch['n']}: {gw} vs {k} ({gw/k:.2f})"); flag += 1
out.insert(1, f'{flag} chapters flagged\n')
with open(ROOT/'reports/versification.md', 'a') as f:
    f.write('\n'.join(out))
print('\n'.join(out))
