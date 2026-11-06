# Agent score with SAVER imagination (pre-registered 25 Oct 2026, before any SAVER-agent run)

Question: does an agent trained inside a SAVER world model play the real game better than one trained inside plain
DIAMOND, under the paper's Atari 100k protocol?

## Game and baseline
Qbert (headroom: paper mean 4499.3 = 0.33 human-normalised; Boxing is near its 100-point ceiling, our runs average
93.9). Baseline = our 5 reproduced Qbert runs (runs/qbert_seed0..4), compared once they are all over.

## What changes (code_saver/ = official commit 5bcd159 + one sampler; official code/ untouched)
Only the diffusion sampler used for imagination while the agent trains (WorldModelEnv). Per imagined frame:
1. Plain DIAMOND step (3 Euler steps). Free check z = mean over pixels of (D1 - D0)^2 from its own estimates.
2. Within the imagination batch (32 trajectories), the 30% of frames with the highest z are regenerated from the same
   noise with the per-step average of 3 denoisers: the current one and the two most recent saved checkpoints of the
   same run (checkpoints/agent_versions, saved every 5 epochs). Until two checkpoints exist, no repair.
Everything else is the paper's config: 100k real steps, 1000 epochs, final test of 100 episodes, epsilon 0.
One speed-only difference: torch.compile of the world-model step is off (dynamic repair subset); math unchanged.

## Runs and decision rule
5 runs (labels 0-4, random seeds as in the official code). Score = final_return_mean of the last 100-episode test.
- E1 (primary): Welch 95% interval of (SAVER-agent mean - reproduced DIAMOND mean) on Qbert. "SAVER helps the agent"
  only if the lower bound > 0; "no harm" if the interval includes 0; "hurts" if the upper bound < 0.
- Report all runs, means, SDs and the paper's numbers.
Known limitation stated up front: SAVER imagination uses ~1.9x the denoiser calls of DIAMOND during agent training;
an equal-compute agent baseline (DIAMOND with 6 Euler steps in imagination) is a follow-up if E1 is positive.

## Amendment A1 (25 Oct 2026, after two smoke runs on Boxing snapshots, before any real run)
Smoke 2 (job 341884) confirmed the repair runs (60,001 of 192,000 imagined frames = 31%) but imagination training ran
2.7 s/it vs ~0.6 s/it for DIAMOND, because torch.compile was off. Changes (speed only, same method):
- Flag = the top 10 of the 32 frames in each imagination batch by z (round(0.3 x 32); fixed size, no ties), instead of
  the batch 70th-percentile threshold.
- The plain and the repair Euler loops are compiled (reduce-overhead, static shapes); snapshot weights are copied in
  place on refresh. The official torch.compile of the reward/termination model stays on, as in DIAMOND.
Smoke 3 (job 341933, compiled, top-k): repair 60,000 of 192,000 imagined frames (31%); imagination training 1.03 it/s
vs ~1.75 it/s for DIAMOND (1.7x slower, consistent with ~1.9x denoiser calls) -> ~5.6 days per 1000-epoch run.
Approved for the 5 real runs (queue entries Qbert+SAVER:0-4).

## Amendment A2 (6 Nov 2026, Khaled: proving the method is top priority; written before seeds 1-4 report)
Seed 0 is known (6046.0). Seeds 1-4 are not. Two arms added on Qbert, 5 runs each, same protocol, new seeds:
- Random flags (labels 10-14): same regeneration and same compute as SAVER, but the 10 of 32 frames are random. Tests whether the check matters.
- DIAMOND 6 steps (labels 20-24): no SAVER, 6 Euler steps in imagination. Equal compute (2x vs SAVER ~1.9x denoiser calls).
Decision, Welch 95% interval on final_return_mean, no extra seeds added after looking:
- G1: SAVER minus DIAMOND 3 steps (reproduced, mean 4367.7), lower bound > 0. This is E1, unchanged.
- G2: SAVER minus DIAMOND 6 steps, lower bound > 0.
- G3: SAVER minus random flags, lower bound > 0.
"SAVER works on Qbert" only if G1, G2 and G3 all pass. If G1 and G2 pass and G3 fails, the gain comes from regeneration, not the check. If G2 fails, spending the compute on steps is as good. Five seeds per arm has low power: an interval that includes 0 means not shown, not no effect. Other games only after this gate. Arms run from code_saver/; seed 0 and the four running SAVER runs use their own src copies and do not change.
