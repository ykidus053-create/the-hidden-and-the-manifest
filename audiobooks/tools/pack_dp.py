#!/usr/bin/env python3
"""Pack sentences into N clips of at most LIMIT chars, as evenly as possible, keeping the order.
usage: pack_dp.py <all_sentences.py> <round dir> <prefix e.g. WDR04> <nclips> <limit>
                  [--rest <next round _sentences.py>] [--stop-before <sentence index>] [--retakes <_patch-list.json>]
<all_sentences.py> defines S = [(printed page, sentence), ...] and optionally HEAD (comment lines for the output file).
The longest prefix of S that fits is used (or the prefix that ends before --stop-before); sentences that do not fit go to --rest.
--retakes: every entry of the JSON list with "state": "pending" has a "retake_text"; each is appended as the LAST sentence of one clip
(never the last clip), with page number 0, so that tools/splice_retake.py can move it into the earlier round and cut it off again.
Writes <round dir>/_sentences.py, _plan.json (cuts, limit, retakes: id -> clip / sentence index) and <prefix>-01..NN.txt."""
import sys, os, json, runpy, itertools
src, rd, pref, N, LIM = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
opt = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None
rest, stop, rt = opt('--rest'), opt('--stop-before'), opt('--retakes')
ns = runpy.run_path(src); S = ns['S']; head = ns.get('HEAD', '')
for _, s in S: assert s.isascii() and '"' not in s and len(s) <= LIM, s[:60]
R = [p for p in json.load(open(rt)) if p.get('state') == 'pending'] if rt else []
for p in R: assert p['retake_text'].isascii() and '"' not in p['retake_text']
L = [len(s) for _, s in S]
def greedy(extra):                              # how many sentences fit when clip k has LIM - extra[k] chars for content
    k, cur, n = 0, -1, 0
    for l in L:
        while k < N and cur + 1 + l > LIM - extra.get(k, 0): k, cur = k + 1, -1
        if k == N: break
        cur += 1 + l; n += 1
    return n
combos = [dict(zip(c, [len(p['retake_text']) + 1 for p in R])) for c in itertools.combinations(range(N - 1), len(R))]
n = max(greedy(e) for e in combos)
if stop is not None: n = min(n, int(stop))
best_plan = None; INF = float('inf'); tot_extra = sum(len(p['retake_text']) + 1 for p in R); target = (sum(L[:n]) + n + tot_extra) / N
for e in combos:
    if greedy(e) < n: continue
    best = [[INF] * (n + 1) for _ in range(N + 1)]; prev = [[-1] * (n + 1) for _ in range(N + 1)]; best[0][0] = 0
    for k in range(1, N + 1):
        ex = e.get(k - 1, 0)
        for j in range(1, n + 1):
            c = -1 + ex
            for i in range(j - 1, -1, -1):
                c += L[i] + 1
                if c > LIM: break
                if best[k-1][i] < INF and best[k-1][i] + (c - target) ** 2 < best[k][j]: best[k][j] = best[k-1][i] + (c - target) ** 2; prev[k][j] = i
    if best[N][n] < INF and (best_plan is None or best[N][n] < best_plan[0]):
        cuts = [n]; j = n
        for k in range(N, 0, -1): j = prev[k][j]; cuts.append(j)
        best_plan = (best[N][n], cuts[::-1], sorted(e))
assert best_plan, 'does not fit'
_, cuts, clips_rt = best_plan
OUT = []; newcuts = [0]; info = {}
for k in range(N):
    OUT += S[cuts[k]:cuts[k+1]]
    if k in clips_rt:
        p = R[clips_rt.index(k)]; info[str(p['id'])] = {'clip': k + 1, 'sentence': len(OUT)}; OUT.append((0, p['retake_text']))
    newcuts.append(len(OUT))
os.makedirs(rd, exist_ok=True)
open(f'{rd}/_sentences.py', 'w').write((head or f'# {pref}: sentences of the recorded clips (page 0 = re-take sentence for an earlier round).\n') + 'S = [\n' + ''.join(f'({p}, {s!r}),\n' for p, s in OUT) + ']\n')
plan = {'cuts': newcuts, 'limit': LIM}
if info: plan['retakes'] = info
json.dump(plan, open(f'{rd}/_plan.json', 'w'))
tot = 0
for k in range(N):
    part = OUT[newcuts[k]:newcuts[k+1]]; txt = ' '.join(s for _, s in part); assert len(txt) <= LIM; tot += len(txt)
    pages = [p for p, _ in part if p]
    open(f'{rd}/{pref}-{k+1:02d}.txt', 'w').write(txt + '\n')
    print(f'{pref}-{k+1:02d}: sentences {newcuts[k]:3d}-{newcuts[k+1]-1:3d}  {len(txt):4d} chars  pages {pages[0]}-{pages[-1]}' + ('  + re-take id ' + str(R[clips_rt.index(k)]['id']) if k in clips_rt else ''))
print(f'used {n} of {len(S)} content sentences, {tot} chars in all; last used: p{S[n-1][0]} {S[n-1][1][:60]!r}')
if n < len(S):
    print(f'left over: {len(S)-n} sentences, {sum(len(s)+1 for _, s in S[n:])} chars; first: p{S[n][0]} {S[n][1][:60]!r}')
    if rest:
        os.makedirs(os.path.dirname(rest), exist_ok=True)
        open(rest, 'w').write('# Sentences already written but not yet recorded (left over from the previous round). Extend this list for the round.\nS = [\n' + ''.join(f'({p}, {s!r}),\n' for p, s in S[n:]) + ']\n')
