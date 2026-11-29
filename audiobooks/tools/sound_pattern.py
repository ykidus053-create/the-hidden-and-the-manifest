#!/usr/bin/env python3
"""Closer look at one spot of a recorded clip, for the cases the recognizer cannot settle (pocketsphinx, bundled en-us model, numpy).

  sound_pattern.py spark    <round> <sentence id> <target word> [before] [after] [digits=spoken ...]
  sound_pattern.py formants <round> <sentence id> <target word> [before] [after] [digits=spoken ...]
  sound_pattern.py score    <round> <sentence id> "<reading 1>" "<reading 2>" ...
  sound_pattern.py letters  <round> "<phrase, letters to test in CAPITALS>" [sentence id] [digits=spoken ...]

Run from audiobooks/. Clips must be decoded to /tmp/asr/wav/<clip>.raw (16 kHz, s16le, mono); _align.json of the round must exist.
"digits=spoken" tells how the voice reads a number of the script, e.g. 113="one thirteen" (default: 103 -> one oh three, 113 -> one thirteen).

spark     one symbol per 10 ms around the target word:
            .  silence      H / h  strong / weak hiss (s, f, the breath of a hard t)
            V  voiced, strong 1.5-3.5 kHz (ee, ay, e)      v  voiced, medium      n  voiced, weak upper bands (n, m, oo, or)
          What it settles for this voice (checked on reference words of rounds 2-10):
            -teen  = gap of 40-120 ms, then 40-80 ms of strong hiss (hard t), then the vowel and a nasal:  ....HHHHHhVVVVVVvvnnn
            -ty    = no gap and no hiss after a vowel, r or n (soft t: thirty, forty, seventy, eighty, ninety): VVVVvvvVVVVV
                     after s or f only a short gap and 20 ms of weak hiss (fifty, sixty)
            eight  = one vowel, then the gap;  eighty = two vowels with a short dip between them
formants  the formants (in hundreds of Hz) of every voiced 10 ms frame, from an LPC fit. For this voice:
            ee (E, T, -teen, -ty)  F2 26-31, flat      oo after t (two)  F2 falls from 23-25 to 20 and lower
            U = y + oo: F2 near 28 for 100 ms, then a fall to 9-13      L = e + l: F1 7.5-8.6 in the middle, F3 stays near 30
            R = ar: F3 drops under 20                  O = oh: F1 5.6-7.3 in the middle, F2 ends near 9-11
score     forced alignment of whole-sentence readings over the sentence window; the sum of the log acoustic scores is printed
          (higher = fits better). Note: an added short word (eight, two, oh) often scores a little higher although nothing was said;
          look at spark to see whether there is room for another syllable.
letters   decodes the phrase with a free choice among the 26 letter names at every capital letter. Sound-alike names can come out
          wrong (E / U, L / R, O / L, W / B); settle those with formants.
"""
import sys, re, json, runpy, os, math, tempfile
import numpy as np
from pocketsphinx import Decoder, get_model_path

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', 'text', 'WebDesign-real-scripts'); RAW = '/tmp/asr/wav'
mp = get_model_path(); HMM = os.path.join(mp, 'en-us', 'en-us')
_base = open(os.path.join(mp, 'en-us', 'cmudict-en-us.dict')).read().splitlines(); _known = {l.split()[0] for l in _base}
_extra = [l for l in open(os.path.join(HERE, 'extra-words.dict')).read().splitlines() if l.strip() and not l.startswith('#') and l.split()[0] not in _known]
EXT = os.path.join(tempfile.gettempdir(), f'sound-pattern-ext-{os.getpid()}.dict'); open(EXT, 'w').write('\n'.join(_base + _extra) + '\n')
HAVE = {re.sub(r'\(\d+\)$', '', l.split()[0]) for l in _base + _extra}
ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = 'x x twenty thirty forty fifty sixty seventy eighty ninety'.split()
LET = 'a b c d e f g h i j k l m n o p q r s t u v w x y z'.split()
SKIP = ('<sil>', '(NULL)', '<s>', '</s>')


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


def spoken_of(s, over={}):
    """the sentence as a list of dictionary words; numbers the way this voice reads them (or as given in over)"""
    out = []
    for tok in re.findall(r"[A-Za-z']+|\d+", s.replace('-', ' ').replace('.', ' ')):
        if tok.isdigit(): out += over[tok].split() if tok in over else num(tok); continue
        w = tok.lower().strip("'")
        if w not in HAVE and w.endswith("'s"): w = w[:-2]
        if w in HAVE: out.append(w)
    return out


def load(rnd):
    d = os.path.join(ROOT, f'round-{int(rnd):02d}')
    return [s for _, s in runpy.run_path(os.path.join(d, '_sentences.py'))['S']], json.load(open(os.path.join(d, '_align.json')))


def window(al, g):
    """(clip name, samples of the part of the clip that the aligner gave to sentence g, with up to 0.15 s on each side)"""
    for name, rows in al.items():
        if not isinstance(rows, list): continue
        for q, (gg, a, b) in enumerate(rows):
            if gg == g:
                raw = open(os.path.join(RAW, name + '.raw'), 'rb').read(); total = len(raw) / 32000
                lo = max(0.0, a - 0.15, (rows[q - 1][2] + a) / 2 if q else 0.0); hi = min(total, b + 0.15, (b + rows[q + 1][1]) / 2 if q + 1 < len(rows) else total)
                return name, raw[int(lo * 16000) * 2:int(hi * 16000) * 2]
    raise SystemExit(f'sentence {g} is not in _align.json')


def align(raw, words):
    """([(word, start s, end s)], sum of log acoustic scores) or (None, None)"""
    dec = Decoder(samprate=16000, hmm=HMM, dict=EXT, loglevel='FATAL', beam=1e-120, wbeam=1e-90, pbeam=1e-120)
    dec.set_align_text(' '.join(words)); dec.start_utt(); dec.process_raw(raw, full_utt=True); dec.end_utt()
    if dec.hyp() is None: return None, None
    segs = list(dec.seg())
    return ([(re.sub(r'\(\d+\)$', '', g.word), g.start_frame / 100, (g.end_frame + 1) / 100) for g in segs if g.word not in SKIP],
            sum(math.log(g.ascore) for g in segs if g.ascore > 0))


def formants(seg, sr=16000, order=14):
    seg = np.append(seg[0], seg[1:] - 0.97 * seg[:-1]) * np.hamming(len(seg))
    r = np.correlate(seg, seg, 'full')[len(seg) - 1:len(seg) + order]
    if r[0] <= 0: return []
    a = np.zeros(order + 1); a[0] = 1; e = r[0]
    for i in range(1, order + 1):                                   # Levinson-Durbin
        k = -(r[i] + np.dot(a[1:i], r[i - 1:0:-1])) / e
        a[1:i + 1] = np.append(a[1:i] + k * a[i - 1:0:-1], k); e *= (1 - k * k)
        if e <= 0: return []
    out = []
    for z in np.roots(a):
        if z.imag > 0:
            fq = np.angle(z) * sr / (2 * np.pi); bw = -np.log(abs(z)) * sr / np.pi
            if 200 < fq < 3600 and bw < 500: out.append(fq)
    return sorted(out)


def frames(x, t0, t1):
    """[(t, symbol, formants)] per 10 ms"""
    rows = []
    for t in np.arange(t0, t1, 0.01):
        seg = x[max(0, int((t - 0.0075) * 16000)):int((t + 0.0175) * 16000)]
        if len(seg) < 300: continue
        sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2; f = np.fft.rfftfreq(len(seg), 1 / 16000); db = lambda m: 10 * np.log10(sp[m].sum() + 1e-9)
        rows.append([t, db(f >= 0), db(f < 1000), db((f >= 1500) & (f < 3500)), db(f >= 3500), formants(seg)])
    mx = max(r[1] for r in rows); out = []
    for t, tot, lo, mid, hi, fm in rows:
        tot -= mx; lo -= mx; mid -= mx; hi -= mx
        out.append((t, '.' if tot < -32 else ('H' if hi > -15 else 'h') if hi > lo + 5 else 'V' if mid >= -30 else 'v' if mid >= -45 else 'n', fm))
    return out


def _part(rnd, g, target, over, before, after):
    S, al = load(rnd); name, raw = window(al, g); ws = spoken_of(S[g], over); segs, _ = align(raw, ws)
    if not segs or len(segs) != len(ws): raise SystemExit(f'round {rnd} sentence {g} ({name}): alignment incomplete - give the spoken form of the numbers')
    hits = [k for k, (w, _, _) in enumerate(segs) if w == target]
    if not hits: raise SystemExit(f'"{target}" is not in: {" ".join(ws)}')
    return name, np.frombuffer(raw, dtype=np.int16).astype(float), segs[max(0, hits[0] - before):hits[0] + after + 1]


def spark(rnd, g, target, over={}, before=1, after=1):
    name, x, part = _part(rnd, g, target, over, before, after); starts = {round(s, 2): w for w, s, e in part}; out = ''
    for t, c, _ in frames(x, part[0][1], part[-1][2]):
        if round(t, 2) in starts: out += f' |{starts[round(t, 2)]}| '
        out += c
    print(f'r{rnd} S{g} {name}{out}')


def formant_track(rnd, g, target, over={}, before=0, after=0):
    name, x, part = _part(rnd, g, target, over, before, after); print(f'r{rnd} S{g} {name}  (formants in hundreds of Hz, one group per voiced 10 ms)')
    for w, a, b in part:
        print(f'   |{w}| {b - a:.2f} s  ' + ' '.join(c if c in '.Hh' else '[' + ','.join(f'{q / 100:.0f}' for q in fm) + ']' for _, c, fm in frames(x, a, b)))


def score(rnd, g, readings):
    S, al = load(rnd); name, raw = window(al, g); base = None; print(f'r{rnd} S{g} {name}: {S[g][:90]}')
    for v in readings:
        ws = [w for w in re.findall(r"[a-z']+", v.lower()) if w in HAVE]; segs, sc = align(raw, ws)
        if sc is None: print(f'      no alignment   {v[:100]}'); continue
        base = sc if base is None else base
        print(f'   {sc:10.1f} ({sc - base:+8.1f}){"" if len(segs) == len(ws) else "  INCOMPLETE"}   {v[:100]}')


def letters(rnd, phrase, over={}, only=None):
    S, al = load(rnd); pw_raw = phrase.split(); pw = [w.lower() for w in pw_raw]; n = len(pw); found = 0
    want = ' '.join(w if len(w) == 1 and w.isupper() else w.lower() for w in pw_raw)
    for g in range(len(S)):
        if only is not None and g != only: continue
        ws = spoken_of(S[g], over); ks = [i for i in range(len(ws) - n + 1) if ws[i:i + n] == pw]
        if not ks or not any(g == r[0] for rows in al.values() if isinstance(rows, list) for r in rows): continue
        name, raw = window(al, g); segs, _ = align(raw, ws)
        if not segs or len(segs) != len(ws): print(f'   S{g} {name}: alignment incomplete'); continue
        for k in ks:
            found += 1; a = max(0, segs[k][1] - 0.08); b = segs[k + n - 1][2] + 0.08
            path = os.path.join(tempfile.gettempdir(), f'sound-pattern-{os.getpid()}.gram')
            open(path, 'w').write('#JSGF V1.0;\ngrammar g;\npublic <s> = ' + ' '.join('<l>' if len(w) == 1 and w.isupper() else w.lower() for w in pw_raw) + ';\n<l> = ' + ' | '.join(LET) + ';\n')
            dec = Decoder(samprate=16000, hmm=HMM, dict=EXT, jsgf=path, loglevel='FATAL', beam=1e-120, wbeam=1e-90, pbeam=1e-120)
            dec.start_utt(); dec.process_raw(raw[int(a * 16000) * 2:int(b * 16000) * 2], full_utt=True); dec.end_utt()
            hyp = [re.sub(r'\(\d+\)$', '', s.word) for s in dec.seg() if s.word not in SKIP] if dec.hyp() else None
            got = ' '.join(h.upper() if len(w) == 1 and w.isupper() else h for h, w in zip(hyp, pw_raw)) if hyp and len(hyp) == n else f'(incomplete: {hyp})'
            print(f'   {"same" if got == want else "DIFF"}  S{g} {name}  written: {want}   heard: {got}')
    if not found: print(f'   phrase not found in round {rnd}: {phrase}')


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) < 3: raise SystemExit(__doc__)
    over = dict(x.split('=', 1) for x in a if re.match(r'^\d+=', x)); a = [x for x in a if not re.match(r'^\d+=', x)]
    try:
        if a[0] in ('spark', 'formants'):
            nums = [int(v) for v in a[4:6]]
            if a[0] == 'spark': spark(int(a[1]), int(a[2]), a[3], over, *(nums or [1, 1])[:2] if len(nums) != 1 else (nums[0], nums[0]))
            else: formant_track(int(a[1]), int(a[2]), a[3], over, *(nums or [0, 0])[:2] if len(nums) != 1 else (nums[0], nums[0]))
        elif a[0] == 'score': score(int(a[1]), int(a[2]), a[3:])
        elif a[0] == 'letters': letters(int(a[1]), a[2], over, int(a[3]) if len(a) > 3 else None)
        else: raise SystemExit(__doc__)
    finally:
        for f in (EXT, os.path.join(tempfile.gettempdir(), f'sound-pattern-{os.getpid()}.gram')):
            if os.path.exists(f): os.remove(f)
