"""A16k (saver_atari/PLAN.md): the frozen A16 pick (dG, 31%, card 5) on Krull blocks K1 and K2. Report-only.
Runs a16_steploc.py's load and analyse unchanged (its source is read up to the dev/fresh branch). Reads only out/krull_a16k{1,2}/run*.npz."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
src = open(f'{D}/a16_steploc.py').read().split("\nif BLOCK == 'dev':")[0]
sys.argv = ['a16_steploc.py', 'fresh']; g = {'__name__': 'a16_steploc'}; exec(compile(src, f'{D}/a16_steploc.py', 'exec'), g)
g['MDE']['krull'] = float('nan')   # A16k: no Krull MDE, intervals only
pk = json.load(open(f'{D}/a16_pick.json')); assert (pk['signal'], pk['rate'], pk['card']) == ('dG', 0.31, 'card5'), pk
print('frozen pick', pk)
for sub in ('a16k1', 'a16k2'):
    c = g['analyse']('krull', sub, only=(pk['signal'],))[(pk['signal'], pk['rate'])][pk['card']]
    ps, rej = sorted((c[b][4], b) for b in ('WE', 'rnd', 'step')), []   # Holm, one-sided 0.025, stop at first miss
    for i, (p, b) in enumerate(ps):
        if p > 0.025 / (3 - i): break
        rej.append(b)
    print(f'krull {sub} H16 (WE=a, rnd=b, step=c) one-sided p: ' + ', '.join(f'{b} {p:.4f}' for p, b in ps) +
          f'; Holm rejects {rej}; {"all three" if len(rej) == 3 else "not all three"}' + (' (K2 decides)' if sub == 'a16k2' else ' (K1 replicate)'))
print('done')
