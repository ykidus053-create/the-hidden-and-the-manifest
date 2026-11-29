#!/usr/bin/env python3
"""Shorten over-long pauses inside a clip.
usage: trim_pause.py <clip.mp3> [--max 2.0] [--keep 1.3] [--apply]
Every pause longer than --max seconds (energy below 3.5 % of the 95th percentile) is cut down to --keep seconds by removing its middle (8 ms fades).
Leading and trailing silence is left alone. Without --apply it only reports. With --apply the clip is re-encoded (libmp3lame, 64 kb/s, 24 kHz mono)."""
import sys, os, subprocess, numpy as np, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 24000; f = sys.argv[1]
opt = lambda k, d: float(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
MAX, KEEP = opt('--max', 2.0), opt('--keep', 1.3)
x = np.frombuffer(subprocess.run([FF, '-v', 'error', '-i', f, '-f', 's16le', '-ar', str(SR), '-ac', '1', '-'], capture_output=True).stdout, dtype=np.int16).astype(np.float64)
hop = 240; e = np.array([np.sqrt(np.mean(x[k:k+hop] ** 2)) for k in range(0, len(x) - hop, hop)]); sil = e < np.percentile(e, 95) * 0.035
ps = []; i = 0
while i < len(sil):
    if sil[i]:
        j = i
        while j < len(sil) and sil[j]: j += 1
        if i > 0 and j < len(sil) and (j - i) * hop / SR > MAX: ps.append((i * hop / SR, j * hop / SR))
        i = j
    else: i += 1
print(f'{os.path.basename(f)}: {len(x)/SR:.2f} s; pauses longer than {MAX} s: {[(round(a, 2), round(b, 2)) for a, b in ps] or "none"}')
if not ps or '--apply' not in sys.argv: sys.exit(0)
out = []; pos = 0; n = int(0.008 * SR)
for a, b in ps:
    cut = (b - a) - KEEP; c0 = (a + b) / 2 - cut / 2; i0, i1 = int(c0 * SR), int((c0 + cut) * SR)
    part = x[pos:i0].copy(); part[-n:] *= np.linspace(1, 0, n); out.append(part); pos = i1
    print(f'  removing {c0:.2f}-{c0+cut:.2f} s ({cut:.2f} s)')
tail = x[pos:].copy(); tail[:n] *= np.linspace(0, 1, n); out.append(tail); y = np.concatenate(out)
p = subprocess.run([FF, '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '64k', '-ar', str(SR), '-ac', '1', f + '.tmp.mp3'], input=np.clip(y, -32768, 32767).astype(np.int16).tobytes())
assert p.returncode == 0; os.replace(f + '.tmp.mp3', f); print(f'  written: {len(y)/SR:.2f} s (64 kb/s)')
