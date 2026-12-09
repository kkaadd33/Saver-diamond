# Meeting script for Prof. Shen, Fri 20 Nov 2026 (about 3 minutes spoken)
Sources: saver_atari/RESULT_g1.md, saver_atari/RESULT_a16.md (l40, l46 Boxing fresh), docs/novelty/NOVELTY_IDEA_P_20261120.md (LucidWM), saver_atari/RESULT_a16n.md, RESULT.md, RESULT_qbert.md, RESULT_krull.md,
saver_atari/PLAN_AGENT.md A3.7 and A4.7, docs/LITERATURE_20261104.md (20 Nov block). No score of labels 30-49 or 100-134 appears here.

---

Hi Professor. I have a short update on the games and metrics, the results, the new method, and the timeline.

Games. We use Atari 100k with five games: Boxing, Qbert, Krull, CrazyClimber and Assault. DIAMOND is reproduced on Boxing, Qbert and Krull, and on all three our mean falls inside the paper's range. CrazyClimber and Assault are paused in the queue and resume after the Qbert runs. All the agent tests run on Qbert.

Metrics. For the agent we use game score, the mean return over 100 test episodes. For the world model we measure frame error (LPIPS), the error of the imagined return, and how well our check picks out bad steps (AUROC, where 0.5 is chance). For the new method we also measure critic-target error, which is how far the value targets the agent learns from are from the real ones.

Results so far. The first agent test for SAVER did not pass. On Qbert, SAVER scored 12.3% above DIAMOND, 4903 against 4368 points over five runs each, but the 95% interval runs from minus 285 to plus 1356, so the gain is not shown. The other SAVER comparisons finish over the next few weeks.

New method. During imagination we run two copies of the world model side by side, the averaged one and the current one. Where their predicted returns disagree most, the agent does not learn from that step; we drop the top 31% of steps. Nothing extra is trained, and it costs twice the denoiser calls, about the same as SAVER. On fresh Qbert data this cut critic-target error by 51% against the averaged model, all five runs improved, and it beat a random mask of the same size by the same margin. It also holds on a second game: on fresh Boxing data the error fell by 25.3% against the averaged model (95% interval minus 54.6 to minus 11.5), and it beat the random mask there too. The same test on Krull is running today, and I will send you that number tonight.

Baselines. The agent test compares 15 runs of the mask with 15 runs of the averaged model and 10 runs of a random mask. SAVER is also compared with random flags and with DIAMOND at 6 denoising steps, which costs the same compute. Queued after those: cutting the return at the first bad step, a trust-weighted return in the style of LucidWM, retrying bad frames, and spending the same compute on more imagination.

Related work. I checked the closest papers, including Liu et al. at AAAI 2026. They train an ensemble of extra networks and drop whole rollouts. Our method trains nothing extra and works step by step inside a pixel diffusion model.

Timeline. The last mask runs start on 1 December, and we read the result once, around 9 to 15 December. Experiments stop on 21 December, the final numbers are in by 10 January, and the ICML paper is due around 22 January. Writing starts in early December.

About inference time. The check and the repair still run only when the world model generates frames, and we never retrain or change the world model. The agent score is different: the agent only uses imagination while it learns, so to measure the score we have to train agents on the checked imagination. The new mask goes one step further than SAVER, because it also tells the agent which imagined steps to skip while learning. I wanted you to know that before the results come in. If you prefer a purely inference-time agent result, I can test planning with the trained world model while the agent plays, using the models we already have. I checked the literature for this. The closest paper, LucidWM, also plans with imagined futures while the agent plays, but it retrains the model with an extra loss to get its trust signal, and it does not use Atari or a diffusion model. Ours needs no retraining. The test would compare planning with the check against the same planning without it at equal compute, plus a random control, and it would run on free GPUs after 1 December so the main runs are not slowed. Would you like me to do it?

One question. The agent test is only on Qbert. If you have free GPUs on your cluster, a second game for the mask would make the paper much stronger. Would that be possible?
