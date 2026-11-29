#!/usr/bin/env python3
"""Looks for words that the voice left out (pocketsphinx forced alignment, bundled en-us model).
The aligner always finds a place for every word of the script, even for a word that was never spoken: such a word is squeezed into the
shortest time the model allows (3 frames of 10 ms per phoneme). This tool aligns each clip and reports the squeezed words:
  A  a word of 3 or more phonemes at (almost) the minimum length (short function words such as "and" are not counted)
  B  two or more neighbouring words at (almost) the minimum length (pairs of short function words such as "of the" are not counted)
  C  four neighbouring words spoken more than twice as fast as the clip's median
  D  a spelled letter (single capital in the script) or a number word at (almost) the minimum length
Every report has to be looked at by hand; a real gap usually shows several squeezed words in a row or a squeezed content word.
If the aligner loses the last word at the end of the clip, the clip is aligned again without that word.
usage: word_check.py <scripts dir> <raw dir (16 kHz s16le .raw)> <prefix> <_sentences.py> [clip numbers ...]
Numbers are expanded the way this voice reads them: 103 -> one oh three, 113 -> one thirteen, 1970 -> nineteen seventy."""
import sys, re, json, runpy, os, tempfile
from pocketsphinx import Decoder, get_model_path
T, R, PRE, SRC = sys.argv[1:5]; ONLY = set(map(int, sys.argv[5:]))
HERE = os.path.dirname(os.path.abspath(__file__)); mp = get_model_path(); HMM = os.path.join(mp, 'en-us', 'en-us')
lines = open(os.path.join(mp, 'en-us', 'cmudict-en-us.dict')).read().splitlines()
PH = {}
for l in lines + [l for l in open(os.path.join(HERE, 'extra-words.dict')).read().splitlines() if l.strip() and not l.startswith('#')]:
    p = l.split(); PH.setdefault(p[0], len(p) - 1)
extra = [l for l in open(os.path.join(HERE, 'extra-words.dict')).read().splitlines() if l.strip() and not l.startswith('#') and l.split()[0] not in {x.split()[0] for x in lines}]
EXT = os.path.join(tempfile.gettempdir(), f'word-check-ext-{os.getpid()}.dict'); open(EXT, 'w').write('\n'.join(lines + extra) + '\n')
ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = 'x x twenty thirty forty fifty sixty seventy eighty ninety'.split()
def num(n):
    n = int(n)
    if n < 20: return [ONES[n]]
    if n < 100: return [TENS[n // 10]] + ([ONES[n % 10]] if n % 10 else [])
    if n < 1000:
        h, r = divmod(n, 100)
        return [ONES[h], 'hundred'] if r == 0 else [ONES[h], 'oh', ONES[r]] if r < 10 else [ONES[h]] + num(r)
    if n < 10000 and n % 1000 < 100: return [ONES[n // 1000], 'thousand'] + (num(n % 1000) if n % 1000 else [])
    if n < 10000: return num(n // 100) + (num(n % 100) if n % 100 >= 10 else (['oh', ONES[n % 100]] if n % 100 else ['hundred']))
    return [c for d in str(n) for c in num(d)]
NUMWORDS = set(ONES + TENS[2:] + ['hundred', 'thousand', 'point'])      # 'oh' is left out: one phoneme, often very short
def words(s):
    """[(word, True if it is a spelled letter or a number word)]"""
    out = []; toks = re.findall(r"[A-Za-z']+|\d+", s.replace('-', ' ').replace('.', ' '))
    for i, tok in enumerate(toks):
        if tok.isdigit(): out += [(w, w != 'oh') for w in num(tok)]; continue
        w = tok.lower().strip("'")
        if w not in PH and w.endswith("'s"): w = w[:-2]
        if w not in PH: continue
        nxt = toks[i + 1] if i + 1 < len(toks) else ''
        letter = len(tok) == 1 and tok.isupper() and not (tok == 'A' and len(nxt) > 1 and nxt.islower())      # "A website" is the article
        out.append((w, letter or w in NUMWORDS))
    return out
STOP = set('and that the of a an in to for or is are as at on it its by with from be was this has can but not you your they them we he she so if'.split())
S = [s for _, s in runpy.run_path(SRC)['S']]; cuts = json.load(open(f'{T}/_plan.json'))['cuts']; total = 0
for c in range(len(cuts) - 1):
    if ONLY and c + 1 not in ONLY: continue
    name = f'{PRE}-{c + 1:02d}'; seq = []; own = []; key = []
    for g in range(cuts[c], cuts[c + 1]):
        w = words(S[g]); seq += [a for a, _ in w]; key += [b for _, b in w]; own += [g] * len(w)
    note = ''
    for drop in (0, 1):
        if drop: seq = seq[:-1]; own = own[:-1]; key = key[:-1]; note = ' (last word left off)'
        dec = Decoder(samprate=16000, hmm=HMM, dict=EXT, loglevel='FATAL', beam=1e-120, wbeam=1e-90, pbeam=1e-120)
        dec.set_align_text(' '.join(seq)); dec.start_utt(); dec.process_raw(open(f'{R}/{name}.raw', 'rb').read(), full_utt=True); dec.end_utt()
        segs = [(g.word, g.start_frame, g.end_frame) for g in dec.seg() if g.word not in ('<sil>', '(NULL)', '<s>', '</s>')] if dec.hyp() else []
        if len(segs) == len(seq): break
    if len(segs) != len(seq): print(f'{name}: alignment incomplete ({len(segs)} of {len(seq)} words) - check by hand'); total += 1; continue
    fr = [e - s + 1 for _, s, e in segs]; ph = [PH.get(w, PH.get(re.sub(r'\(\d+\)$', '', w), 3)) for w, _, _ in segs]
    tight = [f <= 3 * p + 1 for f, p in zip(fr, ph)]; rate = sorted(f / p for f, p in zip(fr, ph))[len(fr) // 2]
    flag = {}
    for i in range(len(seq)):
        if tight[i] and ph[i] >= 3 and seq[i] not in STOP: flag.setdefault(i, set()).add('A')
        if tight[i] and key[i]: flag.setdefault(i, set()).add('D')
        if tight[i] and not (i and tight[i - 1]):                                   # start of a run of squeezed words
            j = i
            while j + 1 < len(seq) and tight[j + 1]: j += 1
            if j > i and (j - i >= 2 or any(seq[k] not in STOP for k in range(i, j + 1))):
                for k in range(i, j + 1): flag.setdefault(k, set()).add('B')
        if i + 4 <= len(seq) and sum(fr[i:i + 4]) / sum(ph[i:i + 4]) < 0.5 * rate:
            for j in range(i, i + 4): flag.setdefault(j, set()).add('C')
    idx = sorted(flag); groups = []
    for i in idx:
        if groups and i - groups[-1][-1] <= 2: groups[-1].append(i)
        else: groups.append([i])
    print(f'{name}: {len(seq)} words{note}, median {rate * 10:.0f} ms per phoneme, {len(groups)} place(s) to look at')
    for gr in groups:
        a, b = max(0, gr[0] - 3), min(len(seq), gr[-1] + 4); total += 1
        txt = ' '.join((f'[{seq[i]} {fr[i] * 10}ms/{ph[i]}ph {"".join(sorted(flag[i]))}]' if i in flag else seq[i]) for i in range(a, b))
        print(f'   S{own[gr[0]]:3d} at {segs[gr[0]][1] / 100:6.2f} s: {txt}')
print(f'\n{total} place(s) to look at')
