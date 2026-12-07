"""A4.22 (saver_atari/PLAN_AGENT.md): last-11 score on Qbert. Exploratory, report-only, does not change G5/G6.
Checkpoint score = mean return of 100 test episodes of one kept agent checkpoint (epochs 950..1000 step 5) in the real environment, played by
the official test path: code/src make_atari_env with the run's env.test settings and make_collector (epsilon 0.0, one env, reset_every_collect),
as trainer.collect_test(final=True). Only the actor-critic is loaded (no world model). The official Dataset is replaced by a counter
(it would keep every frame in RAM and on disk); it does not touch the environment, the policy or the returns.
Blinding: only the labels in ARMS can be played (Qbert A4 started set and the 5 reproduced DIAMOND runs, L = 900 + seed).
  play L EPOCH   one checkpoint -> saver_atari/out/a4_last11/L<L>_e<EPOCH>.json   (seed 1000 * L + EPOCH, A4.22.1)
  todo           "L EPOCH" lines for checkpoints that exist and have no output yet
  check          epoch-1000 checkpoint score beside the run's final_return_mean (RESULT_a4.md), for the outputs present
  report         writes saver_atari/RESULT_a4_last11.md (never overwrites)"""
import json, os, re, resource, socket, sys, time
from pathlib import Path

P = Path(__file__).resolve().parents[1]
BK = Path('/nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019/runs')
OUT = P / 'saver_atari/out/a4_last11'
ARMS = {'DIAMOND 3 steps (reproduced)': [900, 901, 902, 903, 904], 'dG mask': [*range(100, 105), *range(110, 115)],
        'Averaged': [*range(30, 40)], 'Random mask': [*range(105, 110), 120, 121]}
EPOCHS = list(range(950, 1001, 5))
TAG = 'exploratory, report-only, does not change G5/G6'


def run_dir(L): return BK / f'qbert_seed{L - 900}' if L >= 900 else P / f'runs/qbert_saver_seed{L}'
def ckpt(L, e): return run_dir(L) / f'checkpoints/agent_versions/agent_epoch_{e:05d}.pt'
def out(L, e): return OUT / f'L{L}_e{e}.json'
def name(L): return f'seed {L - 900}' if L >= 900 else str(L)


class Counter:   # stands in for data.Dataset inside make_collector: counts, keeps no frames
    name, num_steps, counts_rew, counts_end = 'test_dataset', 0, [0, 0, 0], [0, 0]

    def add_episode(self, ep, *, episode_id=None):
        self.num_steps += len(ep); return 0


def play(L, e):
    assert any(L in v for v in ARMS.values()) and e in EPOCHS, f'label {L} epoch {e} not allowed (A4.22.4)'
    import torch
    sys.path.insert(0, str(P / 'code/src'))
    from omegaconf import OmegaConf
    from coroutines.collector import make_collector, NumToCollect
    from envs import make_atari_env
    from models.actor_critic import ActorCritic, ActorCriticConfig
    from utils import extract_state_dict, set_seed
    torch.set_num_threads(1); t0 = time.time(); seed = 1000 * L + e; set_seed(seed)
    cfg = OmegaConf.load(run_dir(L) / 'config/trainer.yaml'); c = cfg.collection.test
    assert cfg.env.test.id == 'QbertNoFrameskip-v4' and (c.num_envs, c.epsilon, c.num_final_episodes) == (1, 0.0, 100), cfg.env.test
    env = make_atari_env(num_envs=c.num_envs, device=torch.device('cpu'), **cfg.env.test)
    kw = {k: v for k, v in OmegaConf.to_container(cfg.agent.actor_critic, resolve=True).items() if k != '_target_'}
    ac = ActorCritic(ActorCriticConfig(**kw, num_actions=int(env.num_actions))).eval()
    ac.load_state_dict(extract_state_dict(torch.load(ckpt(L, e), map_location='cpu', weights_only=True), 'actor_critic'))
    logs = make_collector(env, ac, Counter(), c.epsilon, reset_every_collect=True, verbose=False).send(NumToCollect(episodes=c.num_final_episodes))
    eps = [d for d in logs if 'return' in d]; assert len(eps) == c.num_final_episodes, len(eps)
    env.close(); OUT.mkdir(parents=True, exist_ok=True); tmp = out(L, e).with_suffix(f'.tmp{os.getpid()}')
    tmp.write_text(json.dumps(dict(label=L, epoch=e, seed=seed, ckpt=str(ckpt(L, e)), returns=[d['return'] for d in eps],
                                   lengths=[d['length'] for d in eps], seconds=time.time() - t0, host=socket.gethostname(),
                                   job=os.environ.get('SLURM_JOB_ID', '?'), maxrss_mb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024)))
    os.replace(tmp, out(L, e))
    print(f'done L{L} e{e}: {sum(d["length"] for d in eps)} steps in {time.time() - t0:.0f} s', flush=True)   # no score in the job log


def load():   # label -> epoch -> record
    return {L: {e: json.loads(out(L, e).read_text()) for e in EPOCHS if out(L, e).exists()} for v in ARMS.values() for L in v}


def finals():   # label -> final_return_mean of the 7 Dec read
    t = (P / 'saver_atari/RESULT_a4.md').read_text()
    return {int(k): float(v) for k, v in re.findall(r'^\| (?:dG mask|Averaged|Random mask) \| (\d+) \| ([0-9.]+) \|', t, re.M)}


def check_lines(D):
    import numpy as np
    F, rows, ok = finals(), [], 0
    for L, d in D.items():
        if 1000 not in d or L not in F: continue
        r = np.array(d[1000]['returns']); se = r.std(ddof=1) / np.sqrt(len(r)); z = (r.mean() - F[L]) / se if se > 0 else float('nan')
        ok += abs(z) <= 2
        rows.append(f'| {L} | {F[L]:.1f} | {r.mean():.1f} | {se:.1f} | {z:+.2f} | {np.std(r):.1f} | {TAG} |')
    head = ['| label | final_return_mean (7 Dec read) | epoch-1000 checkpoint, 100 new episodes | SE of the new mean | difference / SE | SD of the 100 new episodes | status |',
            '|---|---|---|---|---|---|---|']
    return head + rows, ok, len(rows)


def report():
    import subprocess, hashlib
    import numpy as np
    sys.path.insert(0, str(P / 'saver_atari')); from gate_a4 import welch
    dst = P / 'saver_atari/RESULT_a4_last11.md'
    if dst.exists(): sys.exit(f'{dst} exists: never overwritten')
    D = load(); miss = [(L, e) for L, d in D.items() for e in EPOCHS if e not in d and ckpt(L, e).exists()]
    if miss: sys.exit(f'{len(miss)} checkpoints exist but are not evaluated yet: {miss[:8]}')
    arms = {n: [L for L in v if D[L]] for n, v in ARMS.items()}
    sc = {L: {e: float(np.mean(d[e]['returns'])) for e in d} for L, d in D.items() if d}
    S = {n: np.array([np.mean(list(sc[L].values())) for L in v]) for n, v in arms.items()}
    rep = S['DIAMOND 3 steps (reproduced)']; ref = float(rep.mean()) if len(rep) else float('nan')
    pc = lambda x: f'{x:+.1f} ({x / ref * 100:+.1f}%)'
    recs = [r for d in D.values() for r in d.values()]
    jobs = sorted({r['job'] for r in recs}); commit = subprocess.run(['git', '-C', str(P), 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    o = [f'# RESULT A4 last-11 score on Qbert (PLAN_AGENT.md A4.22.2): {TAG}', '',
         f'Every line of this file: {TAG}. The 7 Dec read (saver_atari/RESULT_a4.md: G5, G6 not shown) stands.',
         f'Script saver_atari/eval_last11.py sha256 {sha}, commit {commit}; evaluation jobs {", ".join(jobs)}; report job {os.environ.get("SLURM_JOB_ID", "?")} ({TAG}).',
         f'Last-11 score of a run = mean over its kept checkpoints (epochs 950..1000 step 5) of the mean return of 100 real-environment test episodes '
         f'(official test path, epsilon 0, seed 1000 x L + epoch). Scale: Qbert game score points; % are of the reproduced DIAMOND last-11 mean {ref:.1f} '
         f'(its final_return_mean was 4367.7 in RESULT_a4.md) ({TAG}).',
         f'Evaluated: {len(recs)} checkpoints, {sum(len(r["returns"]) for r in recs)} episodes, {sum(r["seconds"] for r in recs) / 3600:.1f} process-hours of play '
         f'(one policy process and one emulator process each, no GPU, no denoiser calls); checkpoints per run: ' + ', '.join(f'{name(L)}: {len(d)}' for L, d in D.items() if len(d) != 11) +
         ('all 11' if all(len(d) == 11 for d in D.values()) else '') + f' ({TAG}).', '',
         '| arm | runs | last-11 mean | SD across runs | mean within-run SD of the 11 checkpoint scores | share of episodes above 10000 | episodes | status |', '|---|---|---|---|---|---|---|---|']
    for n, v in arms.items():
        if not v: o.append(f'| {n} | 0 | checkpoints not found | | | | | {TAG} |'); continue
        r = np.concatenate([D[L][e]['returns'] for L in v for e in D[L]]); w = np.mean([np.std(list(sc[L].values()), ddof=1) for L in v])
        o.append(f'| {n} | {len(v)} | {S[n].mean():.1f} ({S[n].mean() / ref * 100:.1f}%) | {S[n].std(ddof=1):.1f} | {w:.1f} | {(r > 10000).mean() * 100:.2f}% | {len(r)} | {TAG} |')
    o += ['', f'Welch differences of the last-11 score (gate_a4.welch; no verdict, no Holm step; compute beside each: dG mask 2.0x denoiser calls in training, the others 1.0x) ({TAG}):']
    for a, b, both in (('dG mask', 'Averaged', 1), ('dG mask', 'Random mask', 1), ('dG mask', 'DIAMOND 3 steps (reproduced)', 0), ('Random mask', 'Averaged', 0)):
        if min(len(S[a]), len(S[b])) < 2: o.append(f'- {a} minus {b}: not computed, fewer than 2 runs ({TAG})'); continue
        d, lo, hi, df, p = welch(S[a], S[b]); _, lo2, hi2, _, _ = welch(S[a], S[b], 0.975)
        o.append(f'- {a} minus {b} ({len(S[a])} vs {len(S[b])}): {pc(d)}, Welch 95% [{pc(lo)}, {pc(hi)}]' + (f', 97.5% [{pc(lo2)}, {pc(hi2)}]' if both else '') +
                 f', df {df:.1f}' + (f', one-sided p {p:.4f}' if both else '') + f' ({TAG})')
    rows, ok, n = check_lines(D)
    o += ['', f'Check of the evaluation itself: epoch-1000 checkpoint, 100 new episodes, beside the run\'s final_return_mean; {ok} of {n} labels within 2 SE of the new mean '
          f'(the old mean has its own sampling error, about the same size, so about 84% within 2 SE is expected when both are the same policy) ({TAG}):', ''] + rows
    o += ['', f'Checkpoint scores per run, epochs {EPOCHS[0]}..{EPOCHS[-1]} step 5 ({TAG}):', '',
          '| arm | label | last-11 score | min | max | ' + ' | '.join(map(str, EPOCHS)) + ' | status |', '|---|---|---|---|---|' + '---|' * (len(EPOCHS) + 1)]
    for n, v in arms.items():
        for i, L in enumerate(v):
            x = sc[L]; o.append(f'| {n} | {name(L)} | {S[n][i]:.1f} | {min(x.values()):.0f} | {max(x.values()):.0f} | ' + ' | '.join(f'{x[e]:.0f}' if e in x else '-' for e in EPOCHS) + f' | {TAG} |')
    dst.write_text('\n'.join(o) + '\n'); print('\n'.join(o))


if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'play': play(int(sys.argv[2]), int(sys.argv[3]))
    elif m == 'todo': print('\n'.join(f'{L} {e}' for v in ARMS.values() for L in v for e in EPOCHS if ckpt(L, e).exists() and not out(L, e).exists()))
    elif m == 'check':
        rows, ok, n = check_lines(load()); print('\n'.join(rows)); print(f'{ok} of {n} within 2 SE')
        for d in load().values():
            for e, r in d.items(): print(f"L{r['label']} e{e}: {sum(r['lengths'])} steps, {r['seconds']:.0f} s, maxrss {r['maxrss_mb']:.0f} MB, longest episode {max(r['lengths'])}")
    elif m == 'report': report()
