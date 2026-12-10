#!/usr/bin/env python3
"""Parse the EEBO-TCP A10675 TEI transcription of the 1560 Geneva Bible
into a structured JSON file (original spelling, character-level joins only).

Output: data/bible_raw.json
Item model inside any text run: plain str | {"n": note_id} | {"gap": 1}
"""
import json, re, sys, collections
from pathlib import Path
from lxml import etree

ROOT = Path(__file__).resolve().parent.parent
NS = '{http://www.tei-c.org/ns/1.0}'
T = lambda x: NS + x
LN = lambda e: etree.QName(e).localname if isinstance(e.tag, str) else ''

# (tcp n / div type, id, display name, section)
BOOKS = [
 ("Genesis","GEN","Genesis","OT"),("Exodus","EXO","Exodus","OT"),("Leviticus","LEV","Leviticus","OT"),
 ("Numbers","NUM","Numbers","OT"),("Deuteronomy","DEU","Deuteronomy","OT"),("Joshua","JOS","Joshua","OT"),
 ("Judges","JDG","Judges","OT"),("Ruth","RUT","Ruth","OT"),("1 Samuel","1SA","1 Samuel","OT"),
 ("2 Samuel","2SA","2 Samuel","OT"),("1 Kings","1KI","1 Kings","OT"),("2 Kings","2KI","2 Kings","OT"),
 ("1 Chronicles","1CH","1 Chronicles","OT"),("2 Chronicles","2CH","2 Chronicles","OT"),
 ("prayer of Manasseh","MAN","The Prayer of Manasseh","OT"),
 ("Ezra","EZR","Ezra","OT"),("Nehemiah","NEH","Nehemiah","OT"),("Esther","EST","Esther","OT"),
 ("Job","JOB","Job","OT"),("Psalms","PSA","Psalms","OT"),("Proverbs","PRO","Proverbs","OT"),
 ("Ecclesiastes","ECC","Ecclesiastes","OT"),("Song of Solomon","SNG","Song of Solomon","OT"),
 ("Isaiah","ISA","Isaiah","OT"),("Jeremiah","JER","Jeremiah","OT"),("Lamentations","LAM","Lamentations","OT"),
 ("Ezekiel","EZK","Ezekiel","OT"),("Daniel","DAN","Daniel","OT"),("Hosea","HOS","Hosea","OT"),
 ("Joel","JOL","Joel","OT"),("Amos","AMO","Amos","OT"),("Obadiah","OBA","Obadiah","OT"),
 ("Jonah","JON","Jonah","OT"),("Micah","MIC","Micah","OT"),("Nahum","NAM","Nahum","OT"),
 ("Habakkuk","HAB","Habakkuk","OT"),("Zephaniah","ZEP","Zephaniah","OT"),("Haggai","HAG","Haggai","OT"),
 ("Zechariah","ZEC","Zechariah","OT"),("Malachi","MAL","Malachi","OT"),
 ("1 Esdras","1ES","1 Esdras","AP"),("2 Esdras","2ES","2 Esdras","AP"),("Tobit","TOB","Tobit","AP"),
 ("Judith","JDT","Judith","AP"),("additions to Esther","ESG","The Rest of Esther","AP"),
 ("Wisdom of Solomon","WIS","The Wisdom of Solomon","AP"),("Ecclesiasticus","SIR","Ecclesiasticus","AP"),
 ("Baruch","BAR","Baruch (with the Epistle of Jeremiah)","AP"),
 ("Song_of_the_n3_children","S3Y","The Song of the Three Children","AP"),
 ("Susanna and the elders","SUS","Susanna","AP"),("Bel_and_the_dragon","BEL","Bel and the Dragon","AP"),
 ("1 Maccabees","1MA","1 Maccabees","AP"),("2 Maccabees","2MA","2 Maccabees","AP"),
 ("Matthew","MAT","Matthew","NT"),("Mark","MRK","Mark","NT"),("Luke","LUK","Luke","NT"),("John","JHN","John","NT"),
 ("Acts","ACT","Acts","NT"),("Romans","ROM","Romans","NT"),("1 Corinthians","1CO","1 Corinthians","NT"),
 ("2 Corinthians","2CO","2 Corinthians","NT"),("Galatians","GAL","Galatians","NT"),("Ephesians","EPH","Ephesians","NT"),
 ("Philippians","PHP","Philippians","NT"),("Colossians","COL","Colossians","NT"),
 ("1 Thessalonians","1TH","1 Thessalonians","NT"),("2 Thessalonians","2TH","2 Thessalonians","NT"),
 ("1 Timothy","1TI","1 Timothy","NT"),("2 Timothy","2TI","2 Timothy","NT"),("Titus","TIT","Titus","NT"),
 ("Philemon","PHM","Philemon","NT"),("Hebrews","HEB","Hebrews","NT"),("James","JAS","James","NT"),
 ("1 Peter","1PE","1 Peter","NT"),("2 Peter","2PE","2 Peter","NT"),("1 John","1JN","1 John","NT"),
 ("2 John","2JN","2 John","NT"),("3 John","3JN","3 John","NT"),("Jude","JUD","Jude","NT"),
 ("Revelation","REV","Revelation","NT"),
]

REF_RE = re.compile(r"^\s*(?:[1-4I]+\.?\s*)?[A-Z][A-Za-zéáóíú]{1,12}\.?\s*\d")  # e.g. "Psal. 33 6" / "1. Sam. 2. 3"

class Ctx:
    def __init__(self):
        self.notes = []      # notes collected for current chapter / book-front
        self.counter = 0

def classify(n_attr, text):
    n = (n_attr or '').strip()
    if re.fullmatch(r"\d?[a-z]", n):
        return 'study', n[-1]
    if n == '“' or n == '”':
        return 'gloss', None          # "Or, ..." alternate readings
    if n == '()':
        return 'topic', None          # marginal topic heading ("The 1. day.")
    if n == '*':
        return 'xref', None
    # unlettered
    t = text.strip()
    if REF_RE.match(t) or re.fullmatch(r"[\s\dA-Za-zéáó.,;:&\-]+", t) and re.search(r"\d", t) and len(t) < 120:
        return 'xref', None
    return 'gloss', None

def text_items(el, ctx, skip_notes=False):
    """Flatten an element into a list of items (str, {'n':id}, {'gap':1})."""
    out = []
    def add(s):
        if s:
            out.append(s)
    def walk(e):
        tag = LN(e)
        if tag == 'note':
            if not skip_notes:
                items = text_items(e, ctx, skip_notes=True)
                plain = ''.join(x for x in items if isinstance(x, str))
                kind, mark = classify(e.get('n'), plain)
                ctx.counter += 1
                nid = ctx.counter
                ctx.notes.append({'id': nid, 'kind': kind, 'mark': mark, 'items': items})
                out.append({'n': nid})
            add(e.tail); return
        if tag == 'gap':
            out.append({'gap': 1}); add(e.tail); return
        if tag == 'g':
            ref = e.get('ref', '')
            if ref == 'char:cmbAbbrStroke':
                add('\u0304')
            # EOLhyphen / EOLunhyphen: join the word halves (no hyphen)
            add(e.tail); return
        if tag == 'hi' and e.get('rend') == 'sup':
            # stray superscript note letters keyed in the text: drop the letter
            add(e.tail); return
        if tag in ('pb', 'milestone', 'figure'):
            add(e.tail); return
        if tag == 'desc':
            return
        if tag in ('lb',):
            add(' '); add(e.tail); return
        add(e.text)
        for ch in e:
            walk(ch)
        if e is not el:
            add(e.tail)
    add(el.text)
    for ch in el:
        walk(ch)
    # merge adjacent strings, collapse whitespace
    merged = []
    for x in out:
        if isinstance(x, str) and merged and isinstance(merged[-1], str):
            merged[-1] += x
        else:
            merged.append(x)
    res = []
    for x in merged:
        if isinstance(x, str):
            x = re.sub(r'\s+', ' ', x)
        res.append(x)
    return res

def strip_leading_num(items, n):
    """Remove the leading verse number keyed in the text ('12 And ...')."""
    if items and isinstance(items[0], str):
        s = items[0].lstrip()
        m = re.match(r'^(\d+)\.?\s*', s)
        if m:
            s = s[m.end():]
        items = [s] + items[1:]
    return items

def parse_chapter(div, ctx, chap_n):
    ctx.notes = []
    pending = []
    ch = {'n': chap_n, 'head': None, 'summary': None, 'titles': [], 'verses': [], 'extra': []}
    for e in div:
        tag = LN(e)
        if tag == 'head':
            items = text_items(e, ctx)
            if ch['head'] is None and not ch['verses'] and re.match(r'^\s*(CHAP|PSAL|Chap|Psal)', ''.join(x for x in items if isinstance(x, str))):
                ch['head'] = items
            else:
                # psalm titles / section heads (e.g. ALEPH) -> placed before next verse
                ch['titles'].append({'before': len(ch['verses']), 'items': items})
        elif tag == 'argument':
            ps = e.findall(T('p'))
            items = []
            for p in ps:
                if items: items.append(' ')
                items += text_items(p, ctx)
            ch['summary'] = items
        elif tag == 'p':
            items = text_items(e, ctx)
            n = e.get('n')
            if n is None:
                # unnumbered paragraph: append to previous verse if any, else extra
                pt = plain(items)
                if re.match(r'(THE DESCRIPTION OF THE COVNTREIS|The Tovvnes specified)', pt):
                    continue  # map legends printed inside John 21: not scripture text
                if ch['verses']:
                    if pt[:1].islower():
                        ch['verses'][-1]['items'] += [' '] + items   # continuation of the verse
                    else:
                        ch['extra'].append(items)                  # subscription / trailing text
                else:
                    pending.append(items)
                continue
            items = strip_leading_num(items, n)
            if pending:
                # unnumbered paragraph(s) before the first verse: a title (e.g. a psalm
                # heading) if verse 1 follows, otherwise verse 1 whose number was not keyed
                if re.match(r'1\b', n):
                    for pi in pending:
                        ch['titles'].append({'before': 0, 'items': pi})
                else:
                    ch['verses'].append({'n': '1', 'items': strip_leading_num(pending[0], '1'), 'fixed': 'unnumbered first paragraph'})
                    for pi in pending[1:]:
                        ch['verses'][-1]['items'] += [' '] + pi
                pending.clear()
            ch['verses'].append({'n': n, 'items': items})
        elif tag == 'div':  # sections inside Psalm 119 etc.
            sub = parse_inline_div(e, ctx, ch)
        elif tag == 'note':
            items = text_items(etree.fromstring('<x xmlns="http://www.tei-c.org/ns/1.0"/>'), ctx)
            ctx.counter += 1
            ni = text_items(e, ctx, skip_notes=True)
            ptxt = ''.join(x for x in ni if isinstance(x, str))
            kind, mark = classify(e.get('n'), ptxt)
            ctx.notes.append({'id': ctx.counter, 'kind': kind, 'mark': mark, 'items': ni})
            if ch['verses']:
                ch['verses'][-1]['items'].append({'n': ctx.counter})
            else:
                ch['extra'].append([{'n': ctx.counter}])
        elif tag in ('closer', 'trailer'):
            items = text_items(e, ctx)
            ch['extra'].append(items)
    for pi in pending:
        ch['verses'].append({'n': str(len(ch['verses']) + 1), 'items': pi, 'fixed': 'unnumbered paragraph'})
    ch['notes'] = ctx.notes
    repair_numbers(ch)
    return ch

def vnum(v):
    m = re.match(r'\d+', v['n'] or '')
    return int(m.group()) if m else None

def plain(items):
    return ''.join(x for x in items if isinstance(x, str)).strip()

def repair_numbers(ch):
    """Fix keying slips in verse numbers and split verses that were merged."""
    vs = ch['verses']
    # 0a) chapter summary keyed as a numbered paragraph ("1 ..." followed by another "1")
    if len(vs) > 1 and vnum(vs[0]) == 1 and vnum(vs[1]) == 1 and not ch['summary']:
        ch['summary'] = vs.pop(0)['items']
    # 0b) verse 1 keyed as a heading ("1 THESE ARE ALSO PARABLES ...")
    if vs and vnum(vs[0]) and vnum(vs[0]) > 1:
        for t in list(ch['titles']):
            if t['before'] == 0 and re.match(r'\s*1\s', plain(t['items'])):
                ch['titles'].remove(t)
                vs.insert(0, {'n': '1', 'items': strip_leading_num(t['items'], '1'), 'fixed': 'verse 1 keyed as heading'})
                break
    # 0c) duplicated fragment (page-break artifact): verse text is a prefix of the next verse
    i = 0
    while i + 1 < len(vs):
        a, b = plain(vs[i]['items']), plain(vs[i+1]['items'])
        if a and len(a) < len(b) and b.startswith(a) and vs[i]['n'] == vs[i+1]['n']:
            vs.pop(i); continue
        i += 1
    # 1) sequence repair: a number that breaks an otherwise +1 sequence
    for i, v in enumerate(vs):
        n = vnum(v)
        prev = vnum(vs[i-1]) if i else None
        nxt = vnum(vs[i+1]) if i + 1 < len(vs) else None
        if prev is None or n is None:
            continue
        exp = prev + 1
        if n != exp and (nxt is None or nxt == exp + 1 or n <= prev):
            v['fixed'] = f'number keyed as {v["n"]}'
            v['n'] = str(exp)
    # 2) split merged verses: '... 23 And ...' where 23 is missing
    i = 0
    while i < len(vs):
        n = vnum(vs[i]); nxt = vnum(vs[i+1]) if i + 1 < len(vs) else None
        if n is not None and nxt is not None and nxt > n + 1:
            want = n + 1
            items = vs[i]['items']
            done = False
            for j, x in enumerate(items):
                if isinstance(x, str):
                    m = re.search(r'(?:^|\s)' + str(want) + r'\s+(?=[¶A-Z(])', x)
                    if m and (j > 0 or m.start() > 0):
                        left = items[:j] + [x[:m.start()]]
                        right = [x[m.end():]] + items[j+1:]
                        vs[i]['items'] = left
                        vs.insert(i + 1, {'n': str(want), 'items': right, 'fixed': 'split from merged verse'})
                        done = True
                        break
            if not done:
                i += 1
            else:
                i += 1
            continue
        i += 1

def parse_inline_div(div, ctx, ch):
    for e in div:
        tag = LN(e)
        if tag == 'head':
            ch['titles'].append({'before': len(ch['verses']), 'items': text_items(e, ctx)})
        elif tag == 'p':
            n = e.get('n')
            items = text_items(e, ctx)
            if n is None:
                if ch['verses']:
                    ch['verses'][-1]['items'] += [' '] + items
                continue
            ch['verses'].append({'n': n, 'items': strip_leading_num(items, n)})
        elif tag == 'argument':
            items = []
            for p in e.findall(T('p')):
                items += text_items(p, ctx)
            ch['titles'].append({'before': len(ch['verses']), 'items': items, 'summary': True})

def parse_book(div, ctx):
    ctx.notes = []
    book = {'head': None, 'argument': [], 'front_notes': [], 'chapters': [], 'extra': []}
    chapters = [d for d in div if LN(d) == 'div' and d.get('type') in ('chapter', 'Psalm')]
    # front matter
    for e in div:
        tag = LN(e)
        if tag == 'head' and book['head'] is None:
            book['head'] = text_items(e, ctx)
        elif tag == 'argument':
            for p in e.findall(T('p')):
                book['argument'].append(text_items(p, ctx))
    book['front_notes'] = ctx.notes
    if chapters:
        tn = [d.get('n') for d in chapters]
        ok = all(x and x.isdigit() for x in tn) and all(int(tn[i]) == int(tn[0]) + i for i in range(len(tn)))
        start = int(tn[0]) if ok else 1
        for i, d in enumerate(chapters):
            # chapters numbered by sequence (a few TCP @n values are mis-keyed);
            # keep the TCP start number when consistent (Rest of Esther starts at 11 here)
            ch = parse_chapter(d, ctx, start + i)
            ch['tcp_n'] = d.get('n')
            book['chapters'].append(ch)
    else:
        # single-chapter book: verses directly in the book div
        ctx.notes = []
        fake = etree.Element(T('div'))
        for e in div:
            if LN(e) in ('p', 'note', 'closer', 'trailer'):
                fake.append(e.__copy__())
        ch = parse_chapter(fake, ctx, 1)
        book['chapters'].append(ch)
    return book

def main():
    tree = etree.parse(str(ROOT / 'source' / 'A10675.xml'))
    r = tree.getroot()
    ctx = Ctx()
    bydiv = {}
    for d in r.iter(T('div')):
        ty = d.get('type')
        if ty == 'book':
            bydiv[d.get('n')] = d
        elif ty in ('Song_of_the_n3_children', 'Bel_and_the_dragon'):
            bydiv[ty] = d
    out = {'source': 'EEBO-TCP A10675 (STC 2093), CC0 1.0', 'books': [], 'front': {}}
    for key, bid, name, sec in BOOKS:
        d = bydiv[key]
        b = parse_book(d, ctx)
        b.update({'id': bid, 'name': name, 'section': sec, 'tcp_n': key})
        out['books'].append(b)
        print(f"{bid:4} {name:40} chapters={len(b['chapters']):3} verses={sum(len(c['verses']) for c in b['chapters'])}", file=sys.stderr)
    # prefaces
    for d in r.iter(T('div')):
        if d.get('type') in ('letter', 'to_the_reader'):
            ctx.notes = []
            paras = []
            for e in d.iter(T('head'), T('p'), T('closer'), T('salute'), T('signed'), T('dateline')):
                if any(LN(a) in ('note',) for a in e.iterancestors()):
                    continue
                if LN(e) in ('salute','signed','dateline') and any(LN(a)=='closer' for a in e.iterancestors()):
                    continue
                paras.append({'tag': LN(e), 'items': text_items(e, ctx)})
            out['front'][d.get('type')] = {'paras': paras, 'notes': ctx.notes}
    (ROOT / 'data').mkdir(exist_ok=True)
    with open(ROOT / 'data' / 'bible_raw.json', 'w') as f:
        json.dump(out, f, ensure_ascii=False)
    print('notes total', ctx.counter, file=sys.stderr)

if __name__ == '__main__':
    main()
