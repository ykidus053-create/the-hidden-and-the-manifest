#!/usr/bin/env python3
"""Number check for a recorded round (pocketsphinx, bundled en-us model).
For every sentence that holds a number, the part of the clip that the aligner gave to that sentence (_align.json) is decoded with a
grammar that fixes all other words of the sentence and leaves each number open: digits become a free loop of number words, and a
number written as a word (one ... twelve) becomes a free choice among one ... twelve. Prints what was heard at each number.
usage: num_check.py <scripts dir> <raw dir (16 kHz s16le .raw)> <prefix> <_sentences.py> [sentence ids ...]
Words missing from the model dictionary are taken from tools/extra-words.dict (hand-written phonemes); any other unknown word is left out.
Limits: sound-alike number words (eight / eighty / eighteen, seventy / seventeen) are not told apart reliably by this recognizer."""
import sys, re, json, runpy, os, tempfile, itertools
from pocketsphinx import Decoder, get_model_path
T, R, PRE, SRC = sys.argv[1:5]; ONLY = set(map(int, sys.argv[5:]))
HERE = os.path.dirname(os.path.abspath(__file__)); TMP = tempfile.gettempdir()
mp = get_model_path(); HMM = os.path.join(mp, 'en-us', 'en-us')
lines = open(os.path.join(mp, 'en-us', 'cmudict-en-us.dict')).read().splitlines()
have = {re.sub(r'\(\d+\)$', '', l.split()[0]) for l in lines}
extra = [l for l in open(os.path.join(HERE, 'extra-words.dict')).read().splitlines() if l.strip() and not l.startswith('#') and l.split()[0] not in have]
EXT = os.path.join(TMP, f'num-check-ext-{os.getpid()}.dict'); open(EXT, 'w').write('\n'.join(lines + extra) + '\n'); have |= {l.split()[0] for l in extra}
ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = 'x x twenty thirty forty fifty sixty seventy eighty ninety'.split()
NUMW = ONES[1:13]; LOOPW = ['zero', 'oh'] + ONES[1:] + TENS[2:] + ['hundred', 'thousand']; LOOPSET = set(LOOPW)
def num(n):
    n = int(n)
    if n < 20: return [ONES[n]]
    if n < 100: return [TENS[n // 10]] + ([ONES[n % 10]] if n % 10 else [])
    if n < 1000: return [ONES[n // 100], 'hundred'] + (num(n % 100) if n % 100 else [])
    if n < 10000 and n % 1000 < 100: return [ONES[n // 1000], 'thousand'] + (num(n % 1000) if n % 1000 else [])
    if n < 10000: return num(n // 100) + (num(n % 100) if n % 100 >= 10 else (['oh', ONES[n % 100]] if n % 100 else ['hundred']))
    return [c for d in str(n) for c in num(d)]
def forms(tok):
    """spoken forms that count as right for one digit token"""
    n = int(tok); f = [num(n)]
    if 100 <= n < 1000 and n % 100:
        h, r = divmod(n, 100); f.append([ONES[h]] + (['oh', ONES[r]] if r < 10 else num(r)))      # one oh three, one thirteen
    if n >= 10: f.append([ONES[int(c)] for c in tok])                                              # digit by digit
    return f
def template(s):
    s = re.sub(r'(\d)\.(\d)', r'\1 point \2', s); items = []
    toks = re.findall(r"[A-Za-z']+|\d+", s.replace('-', ' ').replace('.', ' '))
    for i, tok in enumerate(toks):
        if tok.isdigit():
            if items and items[-1][0] == 'num': items[-1][1].append(tok)
            else: items.append(('num', [tok]))
            continue
        w = tok.lower().strip("'")
        if w not in have and w.endswith("'s"): w = w[:-2]
        if w not in have: continue
        prev = toks[i - 1].lower() if i else ''
        items.append(('nw', w) if (w in NUMW[1:] or (w == 'one' and prev in ('number', 'unit', 'step', 'part'))) else ('w', w))
    return items
def decode(raw, items):
    body = ' '.join(v if k == 'w' else '<num>' if k == 'num' else '<nw>' for k, v in items)
    path = os.path.join(TMP, f'num-check-{os.getpid()}.gram')
    open(path, 'w').write('#JSGF V1.0;\ngrammar g;\npublic <s> = ' + body + ';\n<num> = (' + ' | '.join(LOOPW) + ')+;\n<nw> = ' + ' | '.join(NUMW) + ';\n')
    dec = Decoder(samprate=16000, hmm=HMM, dict=EXT, jsgf=path, loglevel='FATAL', beam=1e-120, wbeam=1e-90, pbeam=1e-120)
    dec.start_utt(); dec.process_raw(raw, full_utt=True); dec.end_utt()
    if dec.hyp() is None: return None
    return [re.sub(r'\(\d+\)$', '', g.word) for g in dec.seg() if g.word not in ('<sil>', '(NULL)', '<s>', '</s>')]
def walk(items, hyp):
    res = []; j = 0
    for k, (kind, v) in enumerate(items):
        need = len(items) - k - 1                      # every later item needs at least one word
        if kind == 'w':
            if j >= len(hyp) or hyp[j] != v: return None
            j += 1
        elif kind == 'nw':
            if j >= len(hyp): return None
            res.append((v, [hyp[j]])); j += 1
        else:
            st = j; j += 1
            while j < len(hyp) - need and hyp[j] in LOOPSET: j += 1
            res.append((' '.join(v), hyp[st:j]))
    return res if j == len(hyp) else None
S = [s for _, s in runpy.run_path(SRC)['S']]; al = json.load(open(f'{T}/_align.json')); bad = 0; n_ok = 0
for name in sorted(al):
    rows = al[name]; raw = open(f'{R}/{name}.raw', 'rb').read(); total = len(raw) / 32000
    for q, (g, a, b) in enumerate(rows):
        if ONLY and g not in ONLY: continue
        items = template(S[g])
        if not any(k != 'w' for k, _ in items): continue
        lo = max(0.0, a - 0.15, (rows[q - 1][2] + a) / 2 if q else 0.0); hi = min(total, b + 0.15, (b + rows[q + 1][1]) / 2 if q + 1 < len(rows) else total)
        hyp = decode(raw[int(lo * 16000) * 2:int(hi * 16000) * 2], items)
        res = walk(items, hyp) if hyp else None
        if res is None:
            bad += 1; print(f'{name} S{g:3d}  NO RESULT  hyp={hyp and " ".join(hyp)[:150]}  | {S[g][:70]}'); continue
        for want, heard in res:
            if want in NUMW: ok = heard == [want]
            else: ok = tuple(heard) in {tuple(sum(c, [])) for c in itertools.product(*[forms(t) for t in want.split()])}
            n_ok += ok; bad += (not ok)
            print(f'{name} S{g:3d}  {"ok  " if ok else "DIFF"}  written: {want:<14} heard: {" ".join(heard):<34} | {S[g][:60]}')
print(f'\n{n_ok} numbers heard as written, {bad} to look at')
