Hello everyone,

Alek and I have settled on a plan up to the submission date. Here it is, together with our progress. We will go through it in detail at our next meeting.

The short version: the check finds unreliable imagined steps much better than chance. It does so in quick tests on three games, and a simpler version of it does so on 23 of the 26 Atari 100k games. On game score, our method came out highest on Qbert, about 45% above the reproduced DIAMOND, but its lead over the two controls is not statistically clear. Krull is running as the second test.

I use two terms below. Quick tests (offline) take models that are already trained and measure how wrong their imagined futures are. They take hours. Training runs (online) train a new agent from scratch and give the game score. Each one takes about a week.

1. Progress
- I reproduced DIAMOND and finished the main Qbert test. All 27 new training runs that started before our cut-off date are done, plus the 5 reproduced DIAMOND runs.
- Krull, the same test on a second game, is running. 6 of its 15 runs are finished.
- The error analysis covers all 26 Atari 100k games.
- In a short test, our code with the method switched off trains bit-for-bit like the official DIAMOND code. Differences between the Qbert groups therefore do not come from the code.
- The Qbert result is in the paper draft.

The method has not changed. The world model imagines the same future twice, once with its current weights and once with an average of its recent weights. The agent then leaves out of its learning the steps where the two disagree most. We train no extra network, but imagination costs twice the compute.

2. Results

Quick tests (offline): the check picks out the bad steps.
- Leaving out the flagged steps lowers the error on the remaining steps by about 50% on Qbert, 28% on Krull and 25% on Boxing. This holds in every run, and leaving out random steps barely changes the error. We fixed this test in advance. It passed on Qbert, and Krull repeated it.
- I tried two simpler rules: skip the steps where a reward is predicted, or skip those with the largest imagined return. Each fails on at least one game. Ours helps on all three.
- On DIAMOND's released models for all 26 games, imagination errors concentrate at reward steps in 17 games. A simpler version of our check, which runs the same model twice with different random noise, picks the bad steps better than a random pick in 23 games.
- One caveat on the numbers above. They count only the steps we keep. If we count the error on all steps, including the skipped ones, skipping makes the Qbert error about 10% worse, which is no better than skipping random steps. On Krull and Boxing it helps a little, and across the 26 games it lowers the error by about 1% in the median game. The check tells us where the errors are. Whether skipping them helps is a question for the game score.

Training runs (online): highest score on Qbert, not clear against the controls.
- Average Qbert score over 100 test episodes: our method 6,350 (10 runs), weight averaging alone 6,028 (10 runs), random skipping 4,757 (7 runs), reproduced DIAMOND 4,368 (5 runs).
- We fixed two comparisons in advance, against weight averaging (322 points) and against random skipping (1,593 points). Neither passed. The scores varied between runs far more than I had planned for, so both intervals include zero. Our method is 45% above DIAMOND, but that interval also includes zero, and our method uses twice the compute.
- I also averaged each run's last 11 checkpoints, which is less noisy. The order stays the same: 6,757, 5,819, 4,792 and 4,471. On this score our method is 51% above reproduced DIAMOND, with a 95% interval from +5% to +97%. The gaps to random skipping and to weight averaging still include zero. I computed this score after seeing the result, so it is exploratory.
- Two side results. The first version, which regenerates flagged steps, gave +12% on Qbert (not statistically clear). Letting the agent plan with the world model while it plays lowered the score in both versions we tried, so we stopped that idea.

3. Plan
We have had some issues with the GPU cluster, so each date below is a range.
- 11 Dec: draft with a list of what is still open. 16 Dec (latest 18 Dec): complete draft, with Krull and the extra games marked as pending.
- Between 23 and 27 Dec (latest 3 Jan): Krull, 5 runs per method.
- Between 28 Dec and 6 Jan (latest 10 Jan): the first extra game, Amidar, 3 runs per method. So I expect scores on three games (Qbert, Krull, Amidar), not the six we first planned. I will confirm by 20 Dec whether BattleZone, Frostbite and KungFuMaster can also be complete by 10 Jan.
- DIAMOND on Qbert with the same extra compute as our method: 7 of 10 runs are finished and go into the paper.
- 14 Jan: title, abstract and full author list (authors cannot be added later). 22 Jan: final paper. Prof. Shen, your comments on the 16 December draft by 5 Jan would help most.

4. The paper
The paper leads with what the results support: a check that needs no labels and finds unreliable imagined steps, shown in tests fixed in advance on three games and across the 26 Atari games. It then reports the game-score test on Qbert, where our method scored highest but its lead over the two controls is not statistically clear. Krull decides how strongly we word the method.

I suggest a title that fits this: "Can Diffusion World Models Verify Their Own Imagination? A Label-Free Check and a Pre-Registered Test on Atari 100k". ICML allows title changes until 22 January.

Best,
Khaled
