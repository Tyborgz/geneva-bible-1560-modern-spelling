#!/usr/bin/env python3
"""Modernize spelling only (no rewording) of data/bible_raw.json -> data/bible_modern.json.
Rules (in order, per word):
 1. Character rules: strip 1560 stress accents (Mosés->Moses); vv->w; u/v (vnto->unto, loue->love);
    i/j (iudge->judge, Iesus->Jesus); tilde/macron contractions expanded (vpō->upon, cōmanded->commanded).
 2. Dictionary learned by aligning 1560 verses with the KJV (data/dict_aligned.tsv), plus manual
    overrides (data/spelling_overrides.tsv). Words already valid in modern Bible English are kept,
    unless the alignment shows them to be an old spelling of another word (nether->neither).
 3. Proper names change only for trivial spelling differences (double letters, final -e, y/i):
    Jaakob, Salomon, Ebrewes stay; Iesus->Jesus, Egypte->Egypt.
 4. Remaining unknown words: closest modern word with the same consonant skeleton
    (frute->fruit), only if very similar; otherwise kept as is.
 5. Margin line-break artifacts: two fragments joined when neither/one is a word but the join is.
 Other: &->and, &c->etc., ô/o vocative->O, pilcrows removed. Archaic words (hath, thee, ye, doth,
 shew, -eth endings) are words, not spellings, and are kept.
Writes reports/spelling_dictionary.tsv (every change: old -> new, rule, count).
"""
import json, re, collections, difflib, csv
from pathlib import Path
from lexicon import load, strip_accents, uv_ij, MAC, ROOT
from build_dictionary import base_variants, sk

kjv, kjv_cased, BIB, DWYL = load()
WORD = re.compile(r"[A-Za-zÀ-ÿŕ\u0304]+")

# ---------- dictionaries ----------
ALIGN = {}
for r in csv.DictReader(open(ROOT / 'data/dict_aligned.tsv'), delimiter='\t'):
    ALIGN[r['base']] = (r['kjv'], int(r['count']), int(r['total']), float(r['share']))
OVR = {}
ovp = ROOT / 'data/spelling_overrides.tsv'
if ovp.exists():
    for line in open(ovp):
        if line.strip() and not line.startswith('#'):
            a, b = line.rstrip('\n').split('\t')[:2]
            OVR[a.strip()] = b.strip()

# skeleton index of modern Bible vocabulary
SKI = collections.defaultdict(list)
# sorted() makes the candidate order (and so tie-breaking) independent of Python's hash seed
for w in sorted(BIB):
    if len(w) > 1:
        SKI[sk(w)].append(w)

def triv(w):
    w = re.sub(r'(.)\1+', r'\1', w).replace('y', 'i')
    return re.sub(r'e(s?)$', r'\1', w)

# capitalisation ratio per base (to detect proper names)
CAP = collections.Counter(); ALL = collections.Counter()

def valid(w):
    return w in BIB

stats = collections.Counter()      # (old_base, new, rule) -> count
_cache = {}

def modern_base(b, is_name):
    if not b: return b, "keep"
    """b: lowercase base (after char rules). Returns (modern, rule)."""
    if b in OVR: return OVR[b], 'manual'
    al = ALIGN.get(b)
    if valid(b):
        if al and al[0] != b and al[3] >= 0.9 and al[1] >= 10 and kjv.get(b, 0) < 0.2 * al[2] and not is_name:
            return al[0], 'kjv-align'
        return b, 'keep'
    if al and al[0] != b and (al[1] >= 2 and al[3] >= 0.6 or difflib.SequenceMatcher(None, b, al[0]).ratio() >= 0.8):
        if not is_name or triv(b) == triv(al[0]):
            return al[0], 'kjv-align'
    if is_name:
        return b, 'name-keep'
    # rule pre-normalizations (combinations), validated against the modern Bible vocabulary
    def ops(w):
        yield re.sub(r'cion(s?)$', r'tion\1', w), 'cion->tion'
        if not w.endswith('ies'): yield re.sub(r'ie(s?)$', r'y\1', w), 'ie->y'
        yield re.sub(r'ie', 'y', w), 'ie->y'
        yield re.sub(r'([^aeiou])e$', r'\1', w), 'final-e'
        yield re.sub(r'([^aeiou])e(s|th|d)$', r'\1\2', w), 'medial-e'
        yield re.sub(r'(.)\1e?$', r'\1', w), 'double'
        yield re.sub(r'([aeiouy])i([aeiou])', r'\1j\2', w), 'i->j'
        yield re.sub(r'([bdn])i([aeou])', r'\1j\2', w), 'i->j'
        yield re.sub(r'ye', 'ie', w), 'y->i'
        yield re.sub(r'([bdlnrs])u([aeio])', r'\1v\2', w), 'u->v'
        yield re.sub(r'y', 'i', w), 'y->i'
        yield re.sub(r'oyce', 'oice', w), 'y->i'
    for c1, r1 in ops(b):
        if c1 != b and valid(c1): return c1, r1
    for c1, r1 in ops(b):
        if c1 == b: continue
        for c2, r2 in ops(c1):
            if c2 != c1 and valid(c2): return c2, r1 + '+' + r2
    b2 = re.sub(r'cion(s?)$', r'tion\1', b)
    if not b2: return b, "keep"
    best = None
    for c in SKI.get(sk(b2), []):
        if c[0] != b2[0] and not (b2[0] in 'ij' and c[0] in 'ij'): continue
        r = difflib.SequenceMatcher(None, b2, c).ratio()
        if r >= 0.8:
            score = (r, kjv.get(c, 0))
            if best is None or score > best[0]: best = (score, c)
    if best:
        return best[1], 'skeleton'
    return b2, 'unknown' if b2 not in DWYL else 'keep-dict'

ROMAN_STRICT = re.compile(r'(?=[mdclxvi])m{0,4}(cm|cd|d?c{0,4})(xc|xl|l?x{0,4})(ix|iv|v?i{0,4})')
ROMAN_CTX = re.compile(r'\b(chap|psal|psalm|psa|cap|vers|verse)\b\.?\s*$', re.I)

def modern_token(tok, ctx=None, is_name=None, prev=''):
    core = tok.strip('.,;:?!()[]')
    if core and ROMAN_STRICT.fullmatch(core.lower()) and (
            (core.isupper() and len(core) > 1) or ROMAN_CTX.search(prev or '')
            or (len(core) > 1 and re.fullmatch(r'[ivxl]+', core) and re.search('[xv]', core))):
        stats[(tok.lower(), tok.lower(), 'keep-roman')] += 1
        return tok
    low = tok.lower()
    vs = base_variants(low)
    if is_name is None:
        is_name = ALL[vs[0]] > 0 and CAP[vs[0]] / ALL[vs[0]] > 0.85
    outs = []
    for v in vs:
        key = (v, is_name)
        if key not in _cache: _cache[key] = modern_base(v, is_name)
        outs.append(_cache[key])
    if len(outs) > 1:
        good = [o for o in outs if o[1] != 'unknown' and valid(o[0])]
        if ctx and good:
            inctx = [o for o in good if o[0] in ctx]
            if len(inctx) == 1: good = inctx
        pool = good or outs
        m, rule = max(pool, key=lambda o: kjv.get(o[0], 0))
        rule = rule + '+macron'
    else:
        m, rule = outs[0]
    stats[(low, m, rule)] += 1
    return restore_case(tok, m)

def restore_case(orig, m):
    letters = [c for c in orig if c.isalpha()]
    if not letters: return m
    if len(letters) > 1 and all(c.isupper() for c in letters):
        return m.upper()
    if len(letters) > 2 and letters[0].isupper() and letters[1].isupper() and all(c.islower() for c in letters[2:]):
        return m[:1].upper() + m[1:]       # drop-cap style: ANd, THe, MOses
    if letters[0].isupper():
        return m[:1].upper() + m[1:]
    return m

def is_valid_tok(t):
    vs = base_variants(t.lower())
    return any(valid(v) or (v in ALIGN and ALIGN[v][3] >= 0.6 and ALIGN[v][1] >= 2) or v in OVR for v in vs)

JOIN_OK_RULES = ('manual', 'kjv-align', 'keep', 'cion->tion', 'ie->y', 'final-e', 'medial-e', 'double', 'i->j', 'y->i', 'u->v')

def joins_to_word(t):
    """True if the joined ORIGINAL spelling t maps to a modern word through the dictionary / spelling rules
    (not through the fuzzy skeleton match)."""
    for v in base_variants(t.lower()):
        if v in OVR: return True
        m, rule = modern_base(v, False)
        if rule in ('skeleton', 'unknown', 'keep-dict', 'name-keep'): continue
        if valid(m) or rule in ('manual', 'kjv-align'):
            return True
    return False

def common_word(t):
    """A piece that stands on its own as an ordinary word (3+ letters, valid, used in the KJV)."""
    t = t.lower()
    return len(t) >= 3 and any(valid(v) and kjv.get(v, 0) >= 3 for v in base_variants(t))

JOINS = collections.Counter()
def strong_join(j):
    al = ALIGN.get(j.lower())
    return bool(al) and al[1] >= 5 and al[3] >= 0.9

JOIN_ALLOW = {'afore', 'afraid'}   # a + word joins that are real words
JOIN_BLOCK = {'carkeis', 'lyye', 'lybe', 'nere'}   # joins that looked plausible but are not words split at a line break

def join_fragments(s):
    """Rejoin words split by margin line breaks: 'coue red' -> 'couered', 'mid des' -> 'middes' (->midst).
    The joined ORIGINAL spelling must map to a modern word (dictionary or spelling rules). Guards: both pieces
    ordinary words -> never join; a/i/o + word -> never join; second piece must start lower-case."""
    def rep(m):
        a, b = m.group(1), m.group(2)
        if a.lower() in ('a', 'i', 'o') and len(b) > 3 and is_valid_tok(b) and (a + b).lower() not in JOIN_ALLOW:
            return m.group(0)
        if not b[:1].islower(): return m.group(0)
        va, vb = is_valid_tok(a), is_valid_tok(b)
        if common_word(a) and common_word(b): return m.group(0)
        if va and vb and len(a) > 2 and len(b) > 2: return m.group(0)
        j = a + b
        if j.lower() in JOIN_BLOCK or (b.lower() in ('the', 'and', 'to', 'in', 'is', 'he', 'it', 'is', 'they', 'that', 'this', 'for', 'but', 'not', 'thee', 'thou', 'ye', 'me', 'him', 'them', 'you', 'her', 'his', 'my') and not strong_join(j)): return m.group(0)
        if (not va or not vb) and joins_to_word(j):
            # a fragment that is itself a common word followed by a non-word piece: join only if the other piece is short
            stats[(a + ' ' + b, j, 'join-linebreak')] += 1
            JOINS[(a, b, j)] += 1
            return j
        return m.group(0)
    PAIR = re.compile(r"(?<![A-Za-zÀ-ÿ\u0304])([A-Za-zÀ-ÿŕ\u0304]+) ([A-Za-zÀ-ÿŕ\u0304]+)(?![A-Za-zÀ-ÿ\u0304])")
    for _ in range(2):
        out, pos = [], 0
        while True:
            m = PAIR.search(s, pos)           # pairs may overlap: a failed pair must not hide the next one
            if not m: break
            r = rep(m)
            if r != m.group(0):
                out.append(s[pos:m.start()]); out.append(r); pos = m.end()
            else:
                out.append(s[pos:m.start()]); out.append(m.group(1) + ' '); pos = m.start(2)
        out.append(s[pos:]); s = ''.join(out)
    return s

def modern_text(s, ctx=None):
    s = s.replace('¶', '')
    s = re.sub(r'&\s*c\b\.?', 'etc.', s)
    s = re.sub(r'\s*&\s*', ' and ', s)
    s = join_fragments(s)
    s = WORD.sub(lambda m: modern_token(m.group(0), ctx, prev=s[max(0, m.start()-12):m.start()]), s)
    s = re.sub(r'(?<![A-Za-z])[oô](?=[\s,]+[A-Z])', 'O', s)
    s = re.sub(r'(?<![A-Za-z])ô(?![A-Za-z])', 'O', s)
    s = re.sub(r'\s+([,.;:?!)])', r'\1', s)
    s = re.sub(r'\(\s+', '(', s)
    return re.sub(r'  +', ' ', s)

def mod_items(items, ctx=None):
    out = []
    for x in items:
        if isinstance(x, str):
            out.append(modern_text(x, ctx))
        else:
            out.append(x)
    # tidy spaces at boundaries
    return out

def collect_caps(o):
    if isinstance(o, str):
        for m in re.finditer(r'(^|[.!?:;]\s*|\S)?(\s*)([A-Za-zÀ-ÿŕ\u0304]+)', o):
            w = m.group(3); v = base_variants(w.lower())[0]
            ALL[v] += 1
            if w[0].isupper() and len(w) > 1 and not w[1].isupper():
                CAP[v] += 1
    elif isinstance(o, list):
        for x in o: collect_caps(x)
    elif isinstance(o, dict):
        for k, v in o.items():
            if k == 'items' or k in ('verses', 'chapters', 'books', 'notes', 'argument', 'summary', 'titles', 'head'):
                collect_caps(v)

def main():
    data = json.load(open(ROOT / 'data/bible_raw.json'))
    collect_caps(data)
    from build_dictionary import kjv_verses
    kv = kjv_verses()
    def mod_notes(notes):
        for n in notes: n['items'] = mod_items(n['items'])
    for b in data['books']:
        b['head'] = mod_items(b['head'] or [])
        b['argument'] = [mod_items(p) for p in b['argument']]
        mod_notes(b['front_notes'])
        for ch in b['chapters']:
            if ch['head']: ch['head'] = mod_items(ch['head'])
            if ch['summary']: ch['summary'] = mod_items(ch['summary'])
            for t in ch['titles']: t['items'] = mod_items(t['items'])
            ch['extra'] = [mod_items(e) for e in ch['extra']]
            for v in ch['verses']:
                try: ctx = set(kv.get((b['id'], ch['n'], int(v['n'])), []))
                except: ctx = None
                v['items'] = mod_items(v['items'], ctx)
            mod_notes(ch['notes'])
    for k, f in data['front'].items():
        for p in f['paras']: p['items'] = mod_items(p['items'])
        mod_notes(f['notes'])
    json.dump(data, open(ROOT / 'data/bible_modern.json', 'w'), ensure_ascii=False)
    agg = collections.defaultdict(lambda: [0, ''])
    for (old, new, rule), n in stats.items():
        if old != new:
            k = (old, new); agg[k][0] += n; agg[k][1] = rule
    rows = sorted(agg.items(), key=lambda kv: -kv[1][0])
    with open(ROOT / 'reports/spelling_dictionary.tsv', 'w') as f:
        f.write('original_1560\tmodern\trule\tcount\n')
        for (o, n), (c, r) in rows: f.write(f'{o}\t{n}\t{r}\t{c}\n')
    unk = collections.Counter()
    for (old, new, rule), n in stats.items():
        if rule.startswith('unknown'): unk[new] += n
    with open(ROOT / 'reports/spelling_unresolved.tsv', 'w') as f:
        f.write('word_kept_as_is\tcount\n')
        for w, n in unk.most_common(): f.write(f'{w}\t{n}\n')
    with open(ROOT / 'reports/spelling_joins.tsv', 'w') as f:
        f.write('fragment_a\tfragment_b\tjoined_1560\tcount\n')
        for (a, b, j), c in sorted(JOINS.items(), key=lambda kv: (-kv[1], kv[0])): f.write(f'{a}\t{b}\t{j}\t{c}\n')
    rc = collections.Counter()
    for (o, n, r), c in stats.items():
        rc['changed' if o != n else 'unchanged'] += c
    print('tokens', rc, 'dictionary rows', len(rows), 'unresolved types', len(unk))

if __name__ == '__main__':
    main()
