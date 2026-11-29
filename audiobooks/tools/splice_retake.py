#!/usr/bin/env python3
"""Replace one sentence in a clip by a re-take recorded at the END of a later clip, then cut the re-take off that later clip.
usage: splice_retake.py <target.mp3> <old start s> <old end s> <carrier.mp3> <retake start s> [--apply]
Times are approximate (from the alignment); the tool snaps them to the middle of the nearest pause. Without --apply it only reports.
If <old end> lies within 0.3 s of the end of the target clip, the old sentence is taken to be the LAST one of the clip and is cut to the end.
Target is re-encoded once (64 kb/s mono 24 kHz); the carrier is cut losslessly (stream copy). Originals go to <dir>/superseded/."""
import sys, os, subprocess, shutil, numpy as np, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 24000
tgt, o0, o1, car, r0 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], float(sys.argv[5]); APPLY = '--apply' in sys.argv
def pcm(f):
    r = subprocess.run([FF, '-v', 'error', '-i', f, '-f', 's16le', '-ar', str(SR), '-ac', '1', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.int16).astype(np.float64)
def pauses(x, thr_rel=0.035, minlen=0.12):
    hop = SR // 200; e = np.array([np.sqrt(np.mean(x[i:i+hop]**2)) for i in range(0, len(x) - hop, hop)])
    sil = e < np.percentile(e, 95) * thr_rel; out = []; i = 0
    while i < len(sil):
        if sil[i]:
            j = i
            while j < len(sil) and sil[j]: j += 1
            if (j - i) * hop / SR >= minlen: out.append((i * hop / SR, j * hop / SR))
            i = j
        else: i += 1
    return out
def nearest(ps, t): return min(ps, key=lambda p: abs((p[0] + p[1]) / 2 - t) if not (p[0] - 0.3 <= t <= p[1] + 0.3) else -1)
X, C = pcm(tgt), pcm(car); PX, PC = pauses(X), pauses(C)
END = o1 >= len(X) / SR - 0.3                                   # the old sentence is the last one of the target clip
pa, pr = nearest(PX, o0), nearest(PC, r0); pb = (len(X) / SR, len(X) / SR) if END else nearest(PX, o1)
print(f'target {os.path.basename(tgt)} {len(X)/SR:.2f} s: pause before old sentence {pa[0]:.2f}-{pa[1]:.2f} ({pa[1]-pa[0]:.2f} s), ' + ('old sentence runs to the end of the clip' if END else f'pause after {pb[0]:.2f}-{pb[1]:.2f} ({pb[1]-pb[0]:.2f} s)'))
print(f'carrier {os.path.basename(car)} {len(C)/SR:.2f} s: pause before re-take {pr[0]:.2f}-{pr[1]:.2f} ({pr[1]-pr[0]:.2f} s)')
# speech of the re-take: from 60 ms before its first sound to 120 ms after its last sound
hop = SR // 200; e = np.array([np.sqrt(np.mean(C[i:i+hop]**2)) for i in range(0, len(C) - hop, hop)]); thr = np.percentile(e, 95) * 0.035
loud = np.where(e[int(pr[1] * 200) - 2:] >= thr)[0]; last = (int(pr[1] * 200) - 2 + loud[-1] + 1) / 200
rs, re_ = pr[1] - 0.06, min(last + 0.12, len(C) / SR)
new = C[int(rs * SR):int(re_ * SR)].copy()
# keep the target's own pauses: cut the old sentence from 60 ms before its first sound to 120 ms after its last sound
cs, ce = pa[1] - 0.06, (len(X) / SR if END else pb[0] + 0.12)
f = int(0.008 * SR); ramp = np.linspace(0, 1, f)
new[:f] *= ramp; new[-f:] *= ramp[::-1]
head, tail = X[:int(cs * SR)].copy(), X[int(ce * SR):].copy(); head[-f:] *= ramp[::-1]
if len(tail) >= f: tail[:f] *= ramp
out = np.concatenate([head, new, tail])
print(f'old sentence {cs:.2f}-{ce:.2f} ({ce-cs:.2f} s) -> re-take {rs:.2f}-{re_:.2f} ({re_-rs:.2f} s); clip {len(X)/SR:.2f} -> {len(out)/SR:.2f} s')
cut = pr[0] + min(0.35, (pr[1] - pr[0]) / 2)
print(f'carrier will be cut at {cut:.3f} s (inside the pause before the re-take)')
if not APPLY: sys.exit()
for fpath in (tgt, car):
    d = os.path.join(os.path.dirname(fpath), 'superseded'); os.makedirs(d, exist_ok=True)
    keep = os.path.join(d, os.path.basename(fpath).replace('.mp3', '-original.mp3'))
    if not os.path.exists(keep): shutil.copy2(fpath, keep)
p = subprocess.run([FF, '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '64k', '-ar', str(SR), '-ac', '1', tgt + '.tmp.mp3'], input=np.clip(out, -32768, 32767).astype(np.int16).tobytes())
assert p.returncode == 0; os.replace(tgt + '.tmp.mp3', tgt)
src = os.path.join(os.path.dirname(car), 'superseded', os.path.basename(car).replace('.mp3', '-original.mp3'))
p = subprocess.run([FF, '-v', 'error', '-y', '-i', src, '-t', f'{cut:.3f}', '-c', 'copy', '-write_xing', '0', car + '.tmp.mp3']); assert p.returncode == 0; os.replace(car + '.tmp.mp3', car)
print('applied:', os.path.basename(tgt), f'{len(pcm(tgt))/SR:.2f} s;', os.path.basename(car), f'{len(pcm(car))/SR:.2f} s')
