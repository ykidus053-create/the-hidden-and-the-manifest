#!/usr/bin/env python3
"""Pack sentences into N clips of at most LIMIT chars, as evenly as possible, keeping the order.
usage: pack_dp.py <all_sentences.py> <round dir> <prefix e.g. WDR04> <nclips> <limit> [--rest <next round _sentences.py>] [--stop-before <sentence index>]
<all_sentences.py> defines S = [(printed page, sentence), ...]. The longest prefix of S that fits is used (or the prefix that ends before --stop-before);
the sentences that do not fit are written to --rest. Writes <round dir>/_sentences.py, _plan.json and <prefix>-01..NN.txt."""
import sys, os, json, runpy
src, rd, pref, N, LIM = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
rest = sys.argv[sys.argv.index('--rest') + 1] if '--rest' in sys.argv else None
stop = int(sys.argv[sys.argv.index('--stop-before') + 1]) if '--stop-before' in sys.argv else None
ns = runpy.run_path(src); S = ns['S']; head = ns.get('HEAD', '')
for _, s in S: assert s.isascii() and '"' not in s and len(s) <= LIM, s[:60]
def clips_needed(n):                       # greedy first-fit in order = fewest clips for the first n sentences
    k, cur = 1, -1
    for _, s in S[:n]:
        if cur + 1 + len(s) > LIM: k, cur = k + 1, len(s)
        else: cur += 1 + len(s)
    return k
n = len(S)
while clips_needed(n) > N: n -= 1
if stop is not None: n = min(n, stop)
L = [len(s) for _, s in S[:n]]; target = (sum(L) + n) / N; INF = float('inf')
best = [[INF] * (n + 1) for _ in range(N + 1)]; prev = [[-1] * (n + 1) for _ in range(N + 1)]; best[0][0] = 0
for k in range(1, N + 1):
    for j in range(1, n + 1):
        c = -1
        for i in range(j - 1, -1, -1):
            c += L[i] + 1
            if c > LIM: break
            if best[k-1][i] < INF and best[k-1][i] + (c - target) ** 2 < best[k][j]: best[k][j] = best[k-1][i] + (c - target) ** 2; prev[k][j] = i
assert best[N][n] < INF, 'does not fit'
cuts = [n]; j = n
for k in range(N, 0, -1): j = prev[k][j]; cuts.append(j)
cuts = cuts[::-1]; os.makedirs(rd, exist_ok=True)
open(f'{rd}/_sentences.py', 'w').write((head or f'# {pref}: sentences of the recorded clips.\n') + 'S = [\n' + ''.join(f'({p}, {s!r}),\n' for p, s in S[:n]) + ']\n')
json.dump({'cuts': cuts, 'limit': LIM}, open(f'{rd}/_plan.json', 'w'))
tot = 0
for k in range(N):
    txt = ' '.join(s for _, s in S[cuts[k]:cuts[k+1]]); assert len(txt) <= LIM; tot += len(txt)
    open(f'{rd}/{pref}-{k+1:02d}.txt', 'w').write(txt + '\n'); print(f'{pref}-{k+1:02d}: sentences {cuts[k]:3d}-{cuts[k+1]-1:3d}  {len(txt):4d} chars  pages {S[cuts[k]][0]}-{S[cuts[k+1]-1][0]}')
print(f'used {n} of {len(S)} sentences, {tot} chars; last used: p{S[n-1][0]} {S[n-1][1][:60]!r}')
if n < len(S):
    print(f'left over: {len(S)-n} sentences, {sum(len(s)+1 for _, s in S[n:])} chars; first: p{S[n][0]} {S[n][1][:60]!r}')
    if rest:
        os.makedirs(os.path.dirname(rest), exist_ok=True)
        open(rest, 'w').write('# Sentences already written but not yet recorded (left over from the previous round). Extend this list for the round.\nS = [\n' + ''.join(f'({p}, {s!r}),\n' for p, s in S[n:]) + ']\n')
