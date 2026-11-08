# Paper plan: ICML 2027 (draft 6 Nov 2026, not yet approved)
**Superseded 6 Nov by docs/plan_20261106/MASTER_PLAN.md (approved by Khaled) and PLAN_AGENT.md A3. Read those. Corrections of 8 Nov are at the end (MASTER_PLAN S9).**
Deadline: not official yet. Trackers project abstract 16 Jan and paper 22 Jan 2027 AoE; another lists 28 Jan. Plan for the earlier dates, confirm on icml.cc when the call is out.
Target: all runs over by 1 Jan 2027, then writing.

## Claim to test
A label-free check plus regeneration inside a pixel diffusion world model raises agent score, with no extra trained network, at equal compute.

## Benchmark
Atari 100k, paper protocol: 100k real steps, 1000 epochs, final test of 100 episodes, 5 seeds, Welch 95% interval.
Games: Qbert, Krull, CrazyClimber, Assault. Fixed now, before results. Boxing is left out of agent score: near its ceiling (ours 93.9 of 100), kept for the offline check.
Full 26 games would cost about 780 GPU-days per arm, out of reach. State the 4-game limit in the paper.

## Methods and baselines (agent score, 5 seeds each; PLAN_AGENT.md A2 labels)
| Arm | What it is | Question it answers | Code | New runs | GPU-days (estimate) |
|---|---|---|---|---|---|
| DIAMOND 3 steps | Reproduced baseline | Reference | exists, official code/ | Qbert and Krull done; CrazyClimber and Assault running | 28 left |
| SAVER | M1 check, top 10 of 32, regenerate with 3-checkpoint average | Main method | exists, code_saver/ | Qbert 4 running, 15 new | 7 + 90 |
| DIAMOND 6 steps | Equal compute (about 2x denoiser calls; SAVER about 1.9x) | Does SAVER beat plain extra steps? | exists: world_model_env.diffusion_sampler.num_steps_denoising=6 | 20 | 120 |
| Random flags | Same regeneration on 10 random frames, same compute | Does the check matter at all? | one-line change at saver_sampler.py:71 | 20 | 120 |
| Averaged model | Averaged checkpoints for every frame, no check | The WE lead from A10-A12 | new code in WorldModelEnv | 20 | 80-120 (unknown speed) |

### Other ways to use a check (need runs; Qbert first, not yet in PLAN_AGENT.md)
These answer "why regenerate, when others cut, reweight or use a different signal?"
| Arm | What it is | Comes from | Code | Qbert runs | GPU-days (estimate) |
|---|---|---|---|---|---|
| Truncate | Stop the lambda return at the first flagged step, in the agent | A12 offline, rollout-truncation work | new, small | 5 | 20-30 |
| Reweight | Keep the frames, lower the weight of flagged ones, no regeneration | IDM (score only) | new, small | 5 | 20-30 |
| SAVER with h | Same regeneration, flags from reward-head uncertainty, not M1 | A10, our best check | new, small | 5 | 30 |
Total 70-90 GPU-days on Qbert. Add to the amendment before these runs start. Exact reimplementation of IDM is out of scope: it is built on Dreamer, ours is DIAMOND.

### Published agents (no runs, scores taken from their papers)
Candidates: DIAMOND paper's comparison table, DreamerV3, STORM, IRIS, EAWM. Context only, not matched compute. Confirm each method and per-game score at its source before use; this list is not yet verified.

## Budget (estimates: about 6 days per SAVER-class run, about 4 days per 3-step run)
Required arms: 365 GPU-days. With averaged model: 445-485. With the 3 extra Qbert arms: 515-575. At 12 GPUs 43-48 days; at 16 GPUs 32-36 days. Available 7 Nov to 1 Jan: 55 days. Cluster freezes eat the slack, and today only 2 workers are running.

## Order and gates
1. Restart the frozen runs, add GPUs.
2. Qbert first: 4 SAVER seeds, 5 DIAMOND 6 steps, 5 random flags. Gate about 16 Nov.
3. Gate: go to other games only if SAVER's Welch lower bound > 0 vs DIAMOND 3 steps, and SAVER also beats 6 steps and random flags. Otherwise stop and rethink with Prof. Shen. Do not widen a failed claim.
4. Other 3 games, same arms. Averaged model runs on Qbert first.
5. Claim needs a second game, as PLAN.md requires.
All added arms and this gate must go into PLAN_AGENT.md as an amendment before seeds 1-4 report.

## Overhead table (paper must report)
| Item | Value now | Status |
|---|---|---|
| Denoiser calls vs DIAMOND | ~1.9x | PLAN_AGENT.md, 31% of frames repaired, job 341933 |
| Imagination speed | 1.03 vs ~1.75 it/s, 1.7x slower | smoke job 341933, not the final figure |
| Extra denoiser calls for the check alone | 0 | by design; time not measured |
| Wall time per 1000-epoch run | measure | parse tqdm times from final logs, per arm |
| GPU memory | measure | peak with 2 extra denoisers vs DIAMOND |
| Extra trained networks | 0 | by design |
| Checkpoints stored | every 5 epochs | same as DIAMOND? confirm |
Measure all rows in one short job per arm on the same GPU type.

## Figures
1. Scores per game and arm, every seed shown. 2. Check AUROC, event windows, fresh data. 3. Overhead table.

## Open risks
Qbert 6046 is one seed. A10-A12 repairs failed offline, so we need an explanation if the agent gain holds. Krull check 0.606. Rival search was blocked by Tavily on 6 Nov: redo it.

## Corrections 8 Nov 2026 (MASTER_PLAN S9, AA section 6); the text above is kept as written
- **Budget.** "Available 7 Nov to 1 Jan: 55 days" assumed full capacity and the wrong stop date. Experiments stop Mon 21 Dec 2026 (no new run after it, except A3.8 cases), and the last read date is Sun 10 Jan 2027. Measured capacity is about 43-50% of nominal, so the full Qbert gate lands about 12-18 Dec, not 16 Nov (MASTER_PLAN Section 5).
- **Gate wording.** Order step 3 is replaced by PLAN_AGENT.md A3.3: G1 = SAVER labels 0-4 vs the 5 reproduced runs, G2 = SAVER 0-9 vs DIAMOND 6 steps 20-29, G3 = SAVER 0-9 vs random flags 10-19, each a Welch 95% interval with lower bound > 0. "SAVER works on Qbert" only if all three pass. A gate not passed means not shown, never no effect or "as good". Outcomes and actions: A3.9.
- **"Krull check 0.606"** is h (reward-head entropy), not M1, on event windows (RESULT_a10.md). M1 on Krull is 0.586 on event windows; on worst-LPIPS windows 0.536 [0.494, 0.576] (RESULT_krull.md). The running agents flag frames with M1.
