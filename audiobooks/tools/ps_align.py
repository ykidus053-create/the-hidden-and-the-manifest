#!/usr/bin/env python3
"""Forced alignment of each clip against its script with pocketsphinx (bundled en-us model).
usage: ps_align.py <scripts dir> <raw dir (16 kHz s16le .raw)> <prefix> <_sentences.py>
Per sentence: start, end, duration and chars/s. Flags sentences that are much too short or long for their text."""
import sys, re, json, runpy, os
from pocketsphinx import Decoder, get_model_path
T, R, PRE, SRC = sys.argv[1:5]
S = [s for _, s in runpy.run_path(SRC)['S']]; cuts = json.load(open(f'{T}/_plan.json'))['cuts']
mp = get_model_path(); DICT = {}
for l in open(os.path.join(mp, 'en-us', 'cmudict-en-us.dict')):
    w = l.split()[0]; DICT.setdefault(re.sub(r'\(\d+\)$', '', w), 1)
ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = 'x x twenty thirty forty fifty sixty seventy eighty ninety'.split()
def num(n):
    n = int(n)
    if n < 20: return [ONES[n]]
    if n < 100: return [TENS[n // 10]] + ([ONES[n % 10]] if n % 10 else [])
    if n < 1000: return [ONES[n // 100], 'hundred'] + (num(n % 100) if n % 100 else [])
    if n < 10000 and n % 1000 < 100: return [ONES[n // 1000], 'thousand'] + (num(n % 1000) if n % 1000 else [])   # 2004 -> two thousand four
    if n < 10000: return num(n // 100) + (num(n % 100) if n % 100 >= 10 else (['oh', ONES[n % 100]] if n % 100 else ['hundred']))  # 1965 -> nineteen sixty five
    return [c for d in str(n) for c in num(d)]
def tokens(s):
    """[(raw token, [words]) ...]; an unknown word gets None instead of a word list (it is left out of the alignment text)."""
    out = []
    for tok in re.findall(r"[A-Za-z']+|\d+", s.replace('-', ' ').replace('.', ' ')):
        if tok.isdigit(): out.append((tok, num(tok))); continue
        w = tok.lower().strip("'")
        if w in DICT: out.append((tok, [w]))
        elif w.endswith("'s") and w[:-2] in DICT: out.append((tok, [w[:-2]]))
        else: out.append((tok, None))
    return out
rep = {}
for c in range(10):
    name = f'{PRE}-{c+1:02d}'; sent = S[cuts[c]:cuts[c + 1]]
    seq = []; owner = []; unk = []
    for k, s in enumerate(sent):
        for raw, ws in tokens(s):
            if ws is None: unk.append(raw); continue
            for w in ws: seq.append(w); owner.append(k)
    dec = Decoder(samprate=16000, hmm=os.path.join(mp, 'en-us', 'en-us'), dict=os.path.join(mp, 'en-us', 'cmudict-en-us.dict'), loglevel='FATAL', beam=1e-120, wbeam=1e-90, pbeam=1e-120)
    dec.set_align_text(' '.join(seq)); dec.start_utt(); dec.process_raw(open(f'{R}/{name}.raw', 'rb').read(), full_utt=True); dec.end_utt()
    segs = [(g.word, g.start_frame / 100, g.end_frame / 100) for g in dec.seg() if g.word not in ('<sil>', '(NULL)', '<s>', '</s>')]
    ok = len(segs) == len(seq)
    print(f'== {name}: {len(seq)} words to align, {len(segs)} aligned, unknown left out: {sorted(set(unk))}')
    if not ok: rep[name] = 'alignment failed'; continue
    rows = []
    for k, s in enumerate(sent):
        idx = [i for i, o in enumerate(owner) if o == k]; a, b = segs[idx[0]][1], segs[idx[-1]][2]
        rows.append((cuts[c] + k, a, b, len(s) / max(b - a, .01), s))
    med = sorted(r[3] for r in rows)[len(rows) // 2]
    for g, a, b, cps, s in rows:
        flag = '  <-- CHECK' if (cps > med * 1.35 or cps < med * 0.65) and len(s) > 40 else ''
        print(f'  S{g:3d} {a:6.2f}-{b:6.2f}  {cps:5.1f} ch/s  {s[:58]}{flag}')
    rep[name] = [(g, round(a, 2), round(b, 2)) for g, a, b, _, _ in rows]
json.dump(rep, open(f'{T}/_align.json', 'w'))
