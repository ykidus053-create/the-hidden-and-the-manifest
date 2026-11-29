#!/usr/bin/env python3
"""Pack a sentence list into N clips of <= LIMIT chars, cutting only between sentences, as evenly as possible.
usage: pack.py <_sentences.py> <out dir> <prefix> [N=10] [LIMIT=1500]
Writes <prefix>-01.txt ... (one line each) and _plan.json (first sentence index of each clip + end)."""
import sys, json, os, runpy
src, out, pre = sys.argv[1:4]; N = int(sys.argv[4]) if len(sys.argv) > 4 else 10; LIM = int(sys.argv[5]) if len(sys.argv) > 5 else 1500
S = [s for _, s in runpy.run_path(src)['S']]
for s in S:
    assert s.isascii() and '"' not in s, s[:60]
L = [len(s) for s in S]; n = len(S)
def cost(i, j): return sum(L[i:j]) + (j - i - 1)          # sentences i..j-1 joined by one space
INF = 10**18; target = (sum(L) + n) / N
best = [[INF] * (n + 1) for _ in range(N + 1)]; prev = [[-1] * (n + 1) for _ in range(N + 1)]; best[0][0] = 0
for k in range(1, N + 1):
    for j in range(1, n + 1):
        for i in range(j - 1, -1, -1):
            c = cost(i, j)
            if c > LIM: break
            if best[k - 1][i] < INF:
                v = best[k - 1][i] + (c - target) ** 2
                if v < best[k][j]: best[k][j] = v; prev[k][j] = i
assert best[N][n] < INF, f'does not fit: {sum(L)+n} chars in {N} clips of {LIM}'
cuts = [n]; j = n
for k in range(N, 0, -1): j = prev[k][j]; cuts.append(j)
cuts.reverse(); os.makedirs(out, exist_ok=True)
for k in range(N):
    txt = ' '.join(S[cuts[k]:cuts[k + 1]]); open(f'{out}/{pre}-{k+1:02d}.txt', 'w').write(txt + '\n')
    print(f'{pre}-{k+1:02d}: sentences {cuts[k]:3d}-{cuts[k+1]-1:3d}  {len(txt):4d} chars')
json.dump({'cuts': cuts, 'limit': LIM}, open(f'{out}/_plan.json', 'w'))
print('total chars', sum(L) + n - N, '| sentences', n, '| shortest sentence', min(L))
