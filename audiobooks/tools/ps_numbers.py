#!/usr/bin/env python3
"""Free recognition of number words inside page / section markers (pocketsphinx, JSGF), to catch misread numbers.
usage: ps_numbers.py <scripts dir> <raw dir> <prefix> <_sentences.py>   (needs _align.json from ps_align.py)"""
import sys, re, json, runpy, os, tempfile
from pocketsphinx import Decoder, get_model_path
T, R, PRE, SRC = sys.argv[1:5]
S = [s for _, s in runpy.run_path(SRC)['S']]; AL = json.load(open(f'{T}/_align.json')); mp = get_model_path()
NUM = 'zero | one | two | three | four | five | six | seven | eight | nine | ten | eleven | twelve | twenty | thirty | forty | fifty | sixty | seventy | eighty | ninety | hundred | point'
G = f"#JSGF V1.0;\ngrammar n;\npublic <u> = ( <w> )+ ;\n<w> = {NUM} | page | unit | section | module | on | the | a | and | of | total | periods | for | theory | it | delivers | is | this | which | begins | personal | computer | operate | web | careers | pathways | overview | continues | with | aspect | back | front | end | development | holds | gives | key | aspects ;\n"
gf = tempfile.NamedTemporaryFile('w', suffix='.gram', delete=False); gf.write(G); gf.close()
for name, rows in AL.items():
    raw = open(f'{R}/{name}.raw', 'rb').read()
    for g, a, b in rows:
        s = S[g]
        if not re.search(r'\d', s): continue
        # window: the marker part only (first 5 s of the sentence, or the whole if short)
        b2 = min(b, a + 6.5) if not re.search(r'periods', s) else b
        seg = raw[int(max(a - 0.25, 0) * 16000) * 2:int((b2 + 0.25) * 16000) * 2]
        dec = Decoder(samprate=16000, hmm=os.path.join(mp, 'en-us', 'en-us'), dict=os.path.join(mp, 'en-us', 'cmudict-en-us.dict'), jsgf=gf.name, loglevel='FATAL')
        dec.start_utt(); dec.process_raw(seg, full_utt=True); dec.end_utt()
        hyp = dec.hyp().hypstr if dec.hyp() else None
        print(f'{name} S{g:3d} [{a:6.2f}]  script: {s[:70]}\n{"":22}heard:  {hyp}')
