#!/usr/bin/env python3
"""Lengthen a too-short pause inside a clip (for example a heading that follows the previous sentence without a break).
usage: add_pause.py <clip.mp3> <time s> [--to 0.7] [--apply] [--align <_align.json>]
Looks for the quietest spot within 0.25 s of <time>, measures the pause there and lengthens it to --to seconds by inserting silence
in its middle (8 ms fades). Refuses when there is no real dip (quietest 30 ms less than 20 dB below the loud level of the clip).
Without --apply it only reports. With --apply the clip is re-encoded (libmp3lame, 64 kb/s, 24 kHz mono); with --align the sentence
times of that clip in _align.json are shifted (no new alignment needed)."""
import sys, os, json, subprocess, numpy as np, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 24000; f = sys.argv[1]; t = float(sys.argv[2]); APPLY = '--apply' in sys.argv
opt = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
TO = float(opt('--to', 0.7)); ALIGN = opt('--align', None)
x = np.frombuffer(subprocess.run([FF, '-v', 'error', '-i', f, '-f', 's16le', '-ar', str(SR), '-ac', '1', '-'], capture_output=True, check=True).stdout, dtype=np.int16).astype(np.float64)
hop = SR // 100; e = np.array([np.sqrt(np.mean(x[k:k + hop] ** 2)) for k in range(0, len(x) - hop, hop)]); loud = np.percentile(e, 95)
lo, hi = max(1, int((t - 0.25) * 100)), min(len(e) - 2, int((t + 0.25) * 100))
m = min(range(lo, hi + 1), key=lambda k: e[k - 1:k + 2].mean()); depth = 20 * np.log10(max(e[m - 1:m + 2].mean(), 1e-9) / loud)
a = b = m; thr = loud * 0.035
while a > 0 and e[a - 1] < thr: a -= 1
while b < len(e) - 1 and e[b + 1] < thr: b += 1
have = (b - a + 1) / 100 if e[m] < thr else 0.0; mid = (a + b + 1) / 2 / 100 if have else m / 100 + 0.005
print(f'{os.path.basename(f)} {len(x) / SR:.2f} s: quietest spot near {t:.2f} s is at {mid:.2f} s, {depth:.0f} dB below the loud level, pause there {have:.2f} s')
if depth > -20: sys.exit('no real dip here - nothing done (the words run into each other)')
add = TO - have
if add <= 0.05: sys.exit(f'pause is already {have:.2f} s - nothing to do')
print(f'would insert {add:.2f} s of silence at {mid:.2f} s -> pause {TO:.2f} s, clip {len(x) / SR + add:.2f} s')
if not APPLY: sys.exit()
c = int(mid * SR); n = int(0.008 * SR); ramp = np.linspace(0, 1, n); head, tail = x[:c].copy(), x[c:].copy(); head[-n:] *= ramp[::-1]; tail[:n] *= ramp
out = np.concatenate([head, np.zeros(int(add * SR)), tail])
p = subprocess.run([FF, '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '64k', '-ar', str(SR), '-ac', '1', f + '.tmp.mp3'], input=np.clip(out, -32768, 32767).astype(np.int16).tobytes())
assert p.returncode == 0; os.replace(f + '.tmp.mp3', f); print(f'applied: {os.path.basename(f)} is now {len(out) / SR:.2f} s (64 kb/s)')
if ALIGN:
    al = json.load(open(ALIGN)); name = os.path.basename(f)[:-4]; rows = al[name]
    for r in rows:
        if r[1] >= mid - 0.06: r[1] = round(r[1] + add, 2)
        if r[2] > mid + 0.06: r[2] = round(r[2] + add, 2)
    json.dump(al, open(ALIGN, 'w')); print(f'shifted the sentence times of {name} in {ALIGN}')
