"""Shared lexicon + 1560 base normalization helpers."""
import re, glob, collections, unicodedata, json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
MAC = '\u0304'

def usfm_words(pattern):
    c = collections.Counter()
    for f in glob.glob(pattern):
        for line in open(f, encoding='utf-8'):
            if line.startswith(('\\id', '\\h ', '\\toc', '\\mt', '\\rem', '\\ide')):
                continue
            t = re.sub(r'\\\+?w ([^|\\]*)\|[^\\]*\\\+?w\*', r'\1', line)
            t = re.sub(r'\\f .*?\\f\*', ' ', t)
            t = re.sub(r'\\x .*?\\x\*', ' ', t)
            t = re.sub(r'\\[a-z0-9]+\*?', ' ', t)
            for w in re.findall(r"[A-Za-z]+", t):
                c[w] += 1
    return c

_cache = ROOT / 'data' / 'lexicon_cache.json'
def load():
    if _cache.exists():
        d = json.load(open(_cache))
        return collections.Counter(d['kjv']), collections.Counter(d['kjv_cased']), set(d['bib']), set(d['dwyl'])
    kc = usfm_words(str(ROOT / 'source/kjv/*.usfm'))
    kjv = collections.Counter()
    for w, n in kc.items(): kjv[w.lower()] += n
    bib = set(kjv)
    for sub in ('asv', 'web'):
        for w in usfm_words(str(ROOT / f'source/{sub}/*.usfm')): bib.add(w.lower())
    dwyl = set(l.strip().lower() for l in open(ROOT / 'source/words_alpha.txt'))
    json.dump({'kjv': kjv, 'kjv_cased': kc, 'bib': sorted(bib), 'dwyl': sorted(dwyl)}, open(_cache, 'w'))
    return kjv, kc, bib, dwyl

VOW = set('aeiouy')

def strip_accents(w):
    """Remove acute/grave/circumflex/diaeresis accents (1560 stress marks: Mosés, Israél); keep macron."""
    out = []
    for ch in unicodedata.normalize('NFD', w):
        if unicodedata.combining(ch) and ch != MAC:
            continue
        out.append(ch)
    return unicodedata.normalize('NFC', ''.join(out)).replace('ō', 'o' + MAC).replace('ē', 'e' + MAC).replace('ā', 'a' + MAC).replace('ū', 'u' + MAC).replace('ī', 'i' + MAC)

def uv_ij(w):
    """Deterministic u/v and i/j normalization on a lowercase word (no macrons)."""
    if not w: return w
    s = list(w)
    # initial v before a consonant -> u  (vnto, vp, vs, vse, vtter)
    if s[0] == 'v' and len(s) > 1 and s[1] not in VOW:
        s[0] = 'u'
    # initial i before a vowel -> j  (iudge, ioy, Iesus, Ierusalem) -- not 'i' alone
    if s[0] == 'i' and len(s) > 1 and s[1] in 'aeou':
        s[0] = 'j'
    # medial u between vowels -> v  (haue, loue, euer, Dauid)
    for i in range(1, len(s) - 1):
        if s[i] == 'u' and s[i-1] in 'aeiouy' and s[i+1] in 'aeiouy' and not (s[i-1] == 'q'):
            # avoid 'uu' and diphthong cases like 'eau'
            s[i] = 'v'
    return ''.join(s)
