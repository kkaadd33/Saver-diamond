"""A19 (saver_atari/PLAN.md, S1; exploratory, report-only, nothing picked): 26 Atari 100k games on DIAMOND's released models
(HF eloialonso/diamond, atari_100k/models/<Game>.pt). Phases (games from env GAMES=G1,G2,..., default all 26):
  get    (CPU, internet) download the 26 models and the 2 HF configs into $B/diamond_hf at one pinned revision, write MANIFEST.txt
  data   (GPU) per game 5 collection blocks -> <A19_OUT>/a19_<game>/run<p>.npz; finished blocks are skipped (requeue continues)
  score  (CPU) event share and dN / h ranking metrics -> saver_atari/RESULT_a19_26games.md (A19_DRY=1: <A19_OUT>/RESULT_a19_dry.md)
Reused unchanged: eval_saver.windows, eval_a12.values, eval_a15.rollout (no flag), eval_a13.BATCH, the eval_a12.collect loop (plus the A19
per-block step cap), and a18_audit.py's tools (rel, card5, ratio, ap) with a16_steploc.py's retall and top, run from their own source.
Run with python -I -B. Reads no agent log, wandb or runs/ file."""
import hashlib, os, random, sys, time, traceback
from pathlib import Path
import numpy as np
B = Path('/nfs-stor/zhiqiang.shen/khaled_backup/data'); D = Path(os.path.abspath(__file__)).parent
sys.path.insert(0, str(B / 'research/diamond_repro_20261019/saver_atari'))
import torch
from torch.distributions.categorical import Categorical
import eval_saver as es                       # puts the A16 code/src copy on sys.path; NW and NEP come from the environment
from eval_saver import EPS, H, L, NEP, ROOT, hboot, windows
from eval_a12 import GAMMA, values
from eval_a13 import BATCH
import eval_a15 as e15
from utils import ATARI_100K_GAMES          # official list (code/src/utils.py), 26 games

PHASE = sys.argv[1]; assert PHASE in ('get', 'data', 'score')
GAMES = os.environ['GAMES'].split(',') if os.environ.get('GAMES') else list(ATARI_100K_GAMES)
assert len(ATARI_100K_GAMES) == 26 and set(GAMES) <= set(ATARI_100K_GAMES), GAMES
REPO, DL = 'eloialonso/diamond', B / 'diamond_hf'
OUT19 = Path(os.environ.get('A19_OUT', str(es.OUT)))
SEED0, MAXSTEPS, DRY, RATE = 20268101, int(os.environ.get('A19_MAXSTEPS', 50000)), os.environ.get('A19_DRY') == '1', 0.31
CFGS = ('agent/default.yaml', 'env/atari.yaml')
sha = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest()


def model_cfg(game):
    """Official agent + env config (ROOT/code/config); stops if the HF atari_100k/config copies differ (unresolved comparison). env.train.id
    is the game slot (official default Breakout, HF null) and is set to <Game>NoFrameskip-v4 on both sides first, as play.py --pretrained does."""
    from omegaconf import OmegaConf
    cfg = OmegaConf.create()
    for f in CFGS:
        k = f.split('/')[0]; cfg[k] = OmegaConf.load(ROOT / 'code/config' / f); hf = OmegaConf.load(DL / 'atari_100k/config' / f)
        if k == 'env': cfg.env.train.id = hf.train.id = f'{game}NoFrameskip-v4'
        hf, own = OmegaConf.to_container(hf), OmegaConf.to_container(cfg[k])
        assert hf == own, f'HF config {f} differs from the official one:\n{hf}\n{own}'
    return cfg


def released(game, device):
    from hydra.utils import instantiate
    from agent import Agent
    from envs import make_atari_env
    from utils import extract_state_dict
    cfg = model_cfg(game); mk = lambda: make_atari_env(num_envs=1, device=device, **cfg.env.test)
    env = mk(); na = int(env.num_actions); env.close()
    agent = Agent(instantiate(cfg.agent, num_actions=na)).to(device).eval()
    f = DL / f'atari_100k/models/{game}.pt'; sd = torch.load(f, map_location=device, weights_only=True)   # no pickle code
    for k in ('denoiser', 'rew_end_model', 'actor_critic'): getattr(agent, k).load_state_dict(extract_state_dict(sd, k))
    return agent, mk, na, sha(f)


@torch.no_grad()
def collect(agent, env, device, n_ep, seed):
    """eval_a12.collect (real play, epsilon 0.01, sign of the real reward) plus the A19 cap of MAXSTEPS agent steps per block: the episode
    in progress at the cap is cut and kept. how per episode: 0 game over, 1 time limit (ALE 108k frames), 2 cut by the cap."""
    random.seed(seed); torch.manual_seed(seed)
    ac, eps, how, n = agent.actor_critic, [], [], 0
    obs, _ = env.reset(seed=[seed])
    for _ in range(n_ep):
        hx = torch.zeros(1, ac.lstm_dim, device=device); cx = torch.zeros_like(hx)
        frames, acts, rews = [obs[0]], [], []
        while True:
            logits, _, (hx, cx) = ac.predict_act_value(obs, (hx, cx))
            a = Categorical(logits=logits).sample()
            if random.random() < EPS: a = torch.randint(env.num_actions, (1,), device=device)
            obs, rew, end, trunc, info = env.step(a)
            acts.append(int(a)); rews.append(float(torch.sign(rew[0]))); n += 1
            if bool(end.any() or trunc.any()):
                frames.append(info['final_observation'][0]); how.append(0 if bool(end.any()) else 1); break
            frames.append(obs[0])
            if n >= MAXSTEPS: how.append(2); break
        f = torch.stack(frames).add(1).div(2).mul(255).round().clamp(0, 255).byte().cpu().numpy()
        eps.append((f, np.array(acts, np.int64), np.array(rews, np.float32)))
        if n >= MAXSTEPS: break
    return eps, np.array(how), n


def get():
    from huggingface_hub import HfApi, hf_hub_download
    api = HfApi(); rev = api.model_info(REPO).sha; have = set(api.list_repo_files(REPO, revision=rev))
    want = [f'atari_100k/models/{g}.pt' for g in ATARI_100K_GAMES] + [f'atari_100k/config/{f}' for f in CFGS]
    miss = [f for f in want if f not in have]; assert not miss, f'not on HF at {rev}: {miss}'
    lines = [f'repo {REPO} revision {rev} downloaded {time.strftime("%Y-%m-%dT%H:%M:%S%z")}']; print(lines[0], flush=True)
    for f in want:
        p = Path(hf_hub_download(REPO, f, revision=rev, local_dir=DL, local_dir_use_symlinks=False))
        lines.append(f'{sha(p)} {p.stat().st_size} {f}'); print(lines[-1], flush=True)
    (DL / 'MANIFEST.txt').write_text('\n'.join(lines) + '\n')
    model_cfg('Pong'); print('HF configs equal the official code/config: yes'); print('done')


def data(device):
    from models.diffusion.diffusion_sampler import build_sigmas
    s3, bad = build_sigmas(3, 2e-3, 5.0, 7, device), []
    print(f'device {device} {torch.cuda.get_device_name() if device.type == "cuda" else ""}; NW {es.NW} NEP {NEP} cap {MAXSTEPS}; out {OUT19}', flush=True)
    for game in GAMES:
        try:
            out = OUT19 / f'a19_{game.lower()}'; out.mkdir(parents=True, exist_ok=True)
            todo = [p for p in range(5) if not (out / f'run{p}.npz').exists()]
            if not todo: print(f'{game}: 5 blocks done, skip', flush=True); continue
            agent, mk, na, hsh = released(game, device); rm, ac = agent.rew_end_model, agent.actor_critic
            print(f'{game}: {na} actions, model sha256 {hsh}', flush=True)
            for p in todo:
                t0 = time.time(); seed = SEED0 + 1000 * p; env = mk()
                eps, how, n = collect(agent, env, device, NEP, seed); env.close(); tc = time.time() - t0
                fr, acs, ep, ts = windows([e[:2] for e in eps], seed)
                m = len(fr) // BATCH * BATCH; assert m, f'{len(fr)} windows cannot fill a batch of {BATCH}'
                rng = np.random.default_rng([seed, 13]); o = rng.permutation(len(fr))[:m]   # eval_a15 window order
                fr, acs, ep, ts = fr[o], acs[o], ep[o], ts[o]
                rt = np.stack([eps[e][2][t + L - 1:t + L - 1 + H] for e, t in zip(ep, ts)])
                truth = torch.tensor(fr, device=device).float().div(255).mul(2).sub(1); acts = torch.tensor(acs, device=device)
                ctx, tgt = truth[:, :L], truth[:, L:]
                nz = dict(A=torch.randn(m, H, 3, 64, 64, generator=torch.Generator().manual_seed(seed)).to(device),          # eval_a15's first draw
                          Ai=torch.randn(m, H, 3, 64, 64, generator=torch.Generator().manual_seed(seed + 7919)).to(device))  # A16n independent noise
                bs = [slice(b, b + BATCH) for b in range(0, m, BATCH)]
                res = dict(u=rng.random((m, H)), r_true=rt, episode=ep, t0=ts, n_ep=np.array(len(eps)), how=how, steps=np.array(n),
                           ep_len=np.array([len(e[1]) for e in eps]), model_sha256=np.array(hsh),
                           V_real=torch.cat([values(ac, ctx[b], tgt[b]) for b in bs]).cpu().numpy())
                t1 = time.time()
                for tag, noise in nz.items():
                    V, O = [], []
                    for b in bs:
                        x, ob = e15.rollout(agent.denoiser, None, None, {}, rm, ctx[b], acts[b], noise[b], None, None, s3)
                        V.append(values(ac, ctx[b], x)); O.append(ob)
                    res[f'V_{tag}'] = torch.cat(V).cpu().numpy()
                    for k in ('h', 'pm', 'pp'): res[f'{k}_{tag}'] = torch.cat([q[k] for q in O]).cpu().numpy()
                tmp = out / f'run{p}.part.npz'; np.savez_compressed(tmp, **res); os.replace(tmp, out / f'run{p}.npz')
                print(f'{game} block {p}: {len(eps)} episodes (ended: game over {(how == 0).sum()}, time limit {(how == 1).sum()}, cap {(how == 2).sum()}), '
                      f'{n} steps, collect {tc:.0f}s ({n / max(tc, 1e-9):.0f} steps/s), {m} windows, 2 rollouts + values {time.time() - t1:.0f}s, '
                      f'block {time.time() - t0:.0f}s', flush=True)
            del agent; torch.cuda.empty_cache() if device.type == 'cuda' else None
        except Exception:
            traceback.print_exc(); bad.append(game); print(f'== {game} FAILED', flush=True)
    if bad: print('failed games:', bad); sys.exit(1)
    print('data done')


def score():
    import warnings
    from scipy.stats import rankdata
    warnings.simplefilter('ignore', RuntimeWarning)   # empty-slice means and 0/0 in rare-event bootstrap draws; such values print as nan/inf
    A18 = D / 'a18_audit.py'; s18 = sha(A18); assert s18.startswith('fd198b74'), f'a18_audit.py is not the A18 version (fd198b74): {s18}'
    g = {'__name__': 'a18_audit', '__file__': str(A18)}
    exec(compile(open(A18).read().split('\n# ---- load every block')[0], str(A18), 'exec'), g)   # A18 header: a16 machinery + tools
    retall, top, tools, pc, pv = (g[k] for k in ('retall', 'top', 'tools', 'pc', 'pv'))
    assert g['H'] == H and g['GAMMA'] == GAMMA, 'A16 horizon / gamma differ from eval_saver / eval_a12'
    t0, RES, SIGS = time.time(), [], ('dN', 'h', 'rnd', 'step', 'oracle')
    gsum = lambda x: (x * GAMMA ** np.arange(H)).sum(1)
    wsc = lambda v: np.array([np.convolve(x, np.ones(3) / 3, mode='valid').max() for x in v])   # A15 window score

    def au(y, x):   # eval_a15.a15 au
        n = y.sum(); return float((rankdata(x)[y].sum() - n * (n + 1) / 2) / (n * (len(y) - n))) if 0 < n < len(y) else np.nan

    for game in GAMES:
        d, rng, R, meta = OUT19 / f'a19_{game.lower()}', np.random.default_rng(20261109), {}, []
        for p in range(5):
            z = np.load(d / f'run{p}.npz'); rt = z['r_true']; T = retall(rt, z['V_real'])
            rs = np.where(z['u'] < z['pm_A'], -1., np.where(z['u'] > 1 - z['pp_A'], 1., 0.))   # sampled sign reward (A16)
            e = np.abs(retall(rs, z['V_A']) - T)
            ev = rt != 0; pre = ev.copy()
            for s in (1, 2, 3): pre[:, :-s] |= ev[:, s:]                                        # A16t pre-event
            S = dict(dN=np.abs(retall(z['pp_A'] - z['pm_A'], z['V_A']) - retall(z['pp_Ai'] - z['pm_Ai'], z['V_Ai'])), h=z['h_A'].astype(float),
                     rnd=rng.random(rt.shape), step=np.broadcast_to(np.arange(H, dtype=float), rt.shape).copy(), oracle=e)
            werr = np.abs(gsum(z['pp_A'] - z['pm_A']) - gsum(rt))                                 # A15 window label
            r = dict(p=np.full(len(rt), p), cl=p * 1000 + z['episode'], e=e, ev=ev, pre=pre, wev=ev.any(1), wlab=werr >= np.quantile(werr, 0.7))
            for s, v in S.items(): r[f's_{s}'] = v; r[f'f_{s}'] = top(v, RATE, rng)
            for k, v in r.items(): R.setdefault(k, []).append(v)
            meta.append((int(z['n_ep']), int(z['steps']), np.bincount(z['how'], minlength=3), str(z['model_sha256'])[:12]))
        R = {k: np.concatenate(v) for k, v in R.items()}; N, e = len(R['p']), R['e']; hh = np.full(N, float(H))
        rel, card5, allsteps, ratio, ap, runs = tools(R)
        ra = np.random.default_rng(20261208); boots = hboot(R['p'], R['cl'], 4000, 20261108)
        x = dict(game=game, N=N, bar=float(e.mean()), meta=meta, ncl=len(np.unique(R['cl'])), ev={}, sig={})
        for k in ('ev', 'pre'):
            v = R[k].astype(float)
            x['ev'][k] = None if not v.any() else dict(steps=ratio(v.sum(1), hh), err=ratio((e * v).sum(1), e.sum(1)),
                                                       conc=rel((e * v).sum(1), e.sum(1), v.sum(1), hh))
        O = R['f_oracle']
        for s in SIGS:
            f = R[f'f_{s}']; sc = wsc(R[f's_{s}'])
            per = lambda ix: [au(R['wlab'][j], sc[j]) for j in (ix[(R['p'][ix] == q) & R['wev'][ix]] for q in range(5))]
            ew = None if s in ('step', 'oracle') or not R['wev'].any() else (np.nanmean(per(np.arange(N))), *np.nanquantile([np.nanmean(per(ix)) for ix in boots], [.025, .975]))
            x['sig'][s] = dict(ap=ap(R[f's_{s}'], O, ra), prec=ratio((f & O).sum(1).astype(float), f.sum(1).astype(float)),
                               share=ratio((e * f).sum(1), e.sum(1)), c5=card5(e, f), c5r=card5(e, f, R['f_rnd']), c5s=card5(e, f, R['f_step']), ew=ew)
        sg = x['sig']
        print(f'{game}: {N} windows, {x["ncl"]} episode clusters, mean e {x["bar"]:.4f}; '
              + ('no event step' if x['ev']['ev'] is None else f'event steps {pv(x["ev"]["ev"]["steps"])}, error share {pv(x["ev"]["ev"]["err"])}')
              + '; ' + '; '.join(f'{s} AP {pv(sg[s]["ap"])} share {pv(sg[s]["share"])} c5 vs rnd {pc(sg[s]["c5r"])}' for s in SIGS)
              + f' ({time.time() - t0:.0f} s)', flush=True)
        RES.append(x)

    # ---- result file
    rnd_share = {x['game']: x['sig']['rnd']['share'][0] for x in RES}
    ptw = lambda t: f'{t[0]:.3f} [{t[1]:.3f}, {t[2]:.3f}]'
    job, commit, plan = (os.environ.get(k, '?') for k in ('SLURM_JOB_ID', 'COMMIT', 'A19_PLAN'))
    Lr = [('# RESULT A19 DRY RUN (pipeline check only; numbers not reported)' if DRY else
           '# RESULT A19 (S1): 26 Atari 100k games on DIAMOND\'s released models (exploratory, report-only, nothing picked)'),
          '**Exploratory. Nothing is picked and nothing here is a claim (saver_atari/PLAN.md A19). Offline proxy (critic-target error of the released final agent), not agent score.**',
          f'Plan: saver_atari/PLAN.md A19 ({plan}). Job {job} on {os.uname()[1]}, {time.strftime("%Y-%m-%dT%H:%M:%S%z")}; repo commit {commit}.',
          f'Script saver_atari/a19_26games.py sha256 {sha(os.path.abspath(__file__))}; a18_audit.py {s18[:8]} tools and a16_steploc.py retall/top run unchanged.',
          f'Data: {OUT19}/a19_<game>/run0-4.npz (5 collection blocks per game, seed 20268101 + 1000 p; up to {NEP} episodes and {MAXSTEPS} agent steps per block;',
          f'{es.NW} windows per block before batching, context {L}, horizon {H}). Models: {DL}/MANIFEST.txt (HF {REPO}, pinned revision, sha256 per file).',
          'Unit as A16 with the released model A in place of WE: e_k = |G_k - T_k| (sign-clipped reward points, lower is better). Hierarchical bootstrap',
          '(blocks, then episodes), 4000 draws, seed 20261108, 95% in brackets; blocks are collection seeds of one model, not training seeds.', '',
          '## Data per game', '| Game | windows | episode clusters | episodes per block | agent steps per block | episode ends (game over / time limit / cap) | model sha256 | mean e_k |',
          '|---|---|---|---|---|---|---|---|']
    for x in RES:
        mt = x['meta']; how = sum(m[2] for m in mt)
        Lr.append(f'| {x["game"]} | {x["N"]} | {x["ncl"]} | {" ".join(str(m[0]) for m in mt)} | {" ".join(str(m[1]) for m in mt)} | {how[0]} / {how[1]} / {how[2]} | {mt[0][3]} | {x["bar"]:.4f} |')
    Lr += ['', '## (1) Where the error sits: reward-event steps (true reward nonzero) and pre-event steps (event or one of the 3 steps before it)',
           'Share of all e_k on those steps vs the share of steps they are; ratio = error share / step share (1.0 = no concentration).', '',
           '| Game | event steps (share) | error share at events | ratio | pre-event steps | error share at pre-event | ratio |', '|---|---|---|---|---|---|---|']
    for x in RES:
        c = []
        for k in ('ev', 'pre'):
            v = x['ev'][k]; c += ['no event step'] * 3 if v is None else [ptw(v['steps']), ptw(v['err']), ptw(tuple(t + 1 for t in v['conc'][:3]))]
        Lr.append(f'| {x["game"]} | ' + ' | '.join(c) + ' |')
    Lr += ['', '## (2) Single-model label-free signals vs the oracle (top 31% of e_k per block)',
           'dN = |G^A(noise 1) - G^A(noise 2)| (same released model, two noises; 2.0x); h = reward-head entropy (1.0x); random, step index and oracle are references.',
           'AP chance 0.31, oracle 1. Error share = share of e_k on the 31% flagged steps (random about 0.31). Card 5 = mean e_k over the kept 69% of steps, change vs no',
           'mask, and paired vs random 31% / step index 31% (negative = the signal removes more error than the reference). Event-window AUROC as A15 (0.5 = chance).', '']
    Lr += ['### AP against the oracle label / precision at 31%', '| Game | ' + ' | '.join(SIGS[:4]) + ' |', '|---|' + '---|' * 4]
    Lr += [f'| {x["game"]} | ' + ' | '.join(f'{ptw(x["sig"][s]["ap"])} / {x["sig"][s]["prec"][0]:.3f}' for s in SIGS[:4]) + ' |' for x in RES]
    Lr += ['', '### Share of e_k on the top-31% steps', '| Game | ' + ' | '.join(SIGS) + ' |', '|---|' + '---|' * 5]
    Lr += [f'| {x["game"]} | ' + ' | '.join(ptw(x['sig'][s]['share']) for s in SIGS) + ' |' for x in RES]
    Lr += ['', '### Card 5 at 31%: change of mean e_k over kept steps', '| Game | dN vs no mask | dN vs random | dN vs step | h vs no mask | h vs random | h vs step |', '|---|' + '---|' * 6]
    Lr += [f'| {x["game"]} | ' + ' | '.join(pc(x['sig'][s][c]) for s in ('dN', 'h') for c in ('c5', 'c5r', 'c5s')) + ' |' for x in RES]
    Lr += ['', '### Event-window AUROC (A15 definition; windows with a true reward event)', '| Game | dN | h | random |', '|---|---|---|---|']
    Lr += [f'| {x["game"]} | ' + ' | '.join('-' if x['sig'][s]['ew'] is None else ptw(x['sig'][s]['ew']) for s in ('dN', 'h', 'rnd')) + ' |' for x in RES]
    Lr += ['', f'## Across the {len(RES)} games (descriptive; nothing picked)']
    for s in ('dN', 'h'):
        c = [x['sig'][s]['c5r'] for x in RES]
        Lr.append(f'- {s}: card 5 vs random 31% interval below 0 in {sum(t[2] < 0 for t in c)} games, above 0 in {sum(t[1] > 0 for t in c)}; median AP '
                  f'{np.median([x["sig"][s]["ap"][0] for x in RES]):.3f} (random {np.median([x["sig"]["rnd"]["ap"][0] for x in RES]):.3f}); median error share minus random '
                  f'{np.median([x["sig"][s]["share"][0] - rnd_share[x["game"]] for x in RES]):+.3f}.')
    ev = [x for x in RES if x['ev']['ev'] is not None]
    Lr.append(f'- Events: error ratio at event steps with lower end above 1 in {sum(x["ev"]["ev"]["conc"][1] > 0 for x in ev)} of {len(ev)} games with events; '
              f'median ratio {np.median([x["ev"]["ev"]["conc"][0] + 1 for x in ev]) if ev else float("nan"):.2f}; no event step: '
              + (', '.join(x['game'] for x in RES if x['ev']['ev'] is None) or 'none') + '.')
    Lr += ['', '## Limits', 'One released checkpoint per game (no variance across trained models; blocks differ only in the episodes played). The released models are',
           'not our reproduced runs. dN is not dG (no weight average exists for a single checkpoint). Offline proxy: critic-target error of the final agent;',
           'lower target error has not been shown to raise agent score. The step cap shortens long-episode games (column "cap" above).']
    rf = OUT19 / 'RESULT_a19_dry.md' if DRY else D / 'RESULT_a19_26games.md'
    rf.write_text('\n'.join(Lr) + '\n'); print(f'wrote {rf} ({time.time() - t0:.0f} s)'); print('done')


if __name__ == '__main__':
    if PHASE == 'get': get()
    elif PHASE == 'data': data(torch.device('cuda' if torch.cuda.is_available() else 'cpu'))
    else: score()
