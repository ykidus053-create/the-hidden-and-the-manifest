#!/usr/bin/env python3
"""Web Design module PDF -> text with one block per PRINTED page.
usage: wd_extract.py <pdf> <out.txt>
Block header: === Page N (pdf index i) ===   (N = printed page number from the page header; unnumbered pages get 'front-i')."""
import sys, re, pymupdf
pdf, out = sys.argv[1], sys.argv[2]
d = pymupdf.open(pdf); blocks = []
for i, p in enumerate(d):
    t = p.get_text()
    m = re.search(r'MINISTRY OF EDUCATION\s*\n\s*([0-9]+)\s*\n', t)
    pn = m.group(1) if m else f'front-{i}'
    t = re.sub(r'Grade 11 Web Design and Development\s+Student Module\s*', '', t)
    t = re.sub(r'MINISTRY OF EDUCATION\s*\n\s*[0-9]+\s*\n', '', t)
    t = re.sub(r'Downloaded by [^\n]*\n?|Scan to open on Studocu\n?|lOMoARcPSD\|\d+\n?', '', t)
    lines = [l.rstrip() for l in t.split('\n')]
    # join the bullet sign with its text, drop empty runs
    res = []
    for l in lines:
        if not l.strip():
            if res and res[-1] != '': res.append('')
            continue
        if res and res[-1].strip() in ('•', 'o', '', '➢', '✓', '-') and res[-1].strip():
            res[-1] = res[-1].strip() + ' ' + l.strip()
        else: res.append(l)
    blocks.append(f'=== Page {pn} (pdf index {i}, images {len(p.get_images())}) ===\n' + '\n'.join(res).strip() + '\n')
open(out, 'w').write('\n'.join(blocks)); print(out, len(d), 'pdf pages,', sum(len(b) for b in blocks), 'chars')
