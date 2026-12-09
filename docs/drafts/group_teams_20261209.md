Hello everyone,

Alek and I have settled on a plan up to the submission date. Here it is, together with our progress. We will go through it in detail at our next meeting.

The short version: our check flags the steps where the world model's imagination is unreliable. Of the steps it flags, 53 to 56% are among the truly worst 31% of steps on Qbert, Krull and Boxing, where a random pick gets 31%. It passed a test fixed in advance on Qbert, and Krull repeated it. A related check beats a random pick on 23 of the 26 Atari 100k games. On game score, our method has the highest average on Qbert, but the spread between runs is large and its lead over the two controls is not statistically clear. Krull is running as the second score test.

Some terms. Quick tests (offline) take models that are already trained and measure how wrong their imagined futures are. They take hours to a few days. Training runs (online) train a new agent from scratch and give the game score. Each one takes about a week. Reproduced DIAMOND means our own runs of the unchanged DIAMOND baseline. The two controls are weight averaging alone, and skipping random steps instead of the flagged ones.

1. Progress
- I reproduced DIAMOND and finished the main Qbert test. All 27 new training runs that started before the cut-off date we had set are done, plus the 5 reproduced DIAMOND runs.
- Krull, the same test on a second game, is running. 6 of its 15 runs are finished.
- The error analysis covers all 26 Atari 100k games.
- In a short test, our code with the method switched off trains bit-for-bit like the official DIAMOND code, which argues against the code as a cause of differences between the Qbert groups.
- The Qbert result is in the paper draft.

The method: the world model imagines the same future twice, once with its current weights and once with an average of its recent weights. The agent then leaves out of its learning the 31% of steps where the two disagree most (the flagged steps). We train no extra network, but imagination costs twice the compute.

2. Results

Quick tests (offline): the check picks out bad steps.
- Leaving out the flagged steps lowers the error on the remaining steps by about 50% on Qbert, 28% on Krull and 25% on Boxing. This holds in every run, and leaving out random steps barely changes the error. We fixed the Qbert test in advance and it passed. Krull repeated it. Boxing was an extra check.
- On DIAMOND's released models for all 26 games, imagination errors concentrate at reward steps in 17 games. A related check, which runs the same model twice with different random noise, beats a random pick in 23 games. This analysis is exploratory.
- One caveat on these numbers. They count only the steps we keep. If we count the error on all steps, including the skipped ones, skipping makes the Qbert error about 10% worse, which is no better than skipping random steps. On Krull and Boxing it helps a little, and across the 26 games it lowers the error by about 1% in the median game. The check tells us where the errors are. Whether skipping them helps is a question for the game score.

Training runs (online): highest average on Qbert, not clear against the controls.
- Average Qbert score over 100 test episodes: our method 6,350 (10 runs), weight averaging alone 6,028 (10 runs), random skipping 4,757 (7 runs), reproduced DIAMOND 4,368 (5 runs).
- We fixed two comparisons in advance, against weight averaging (322 points) and against random skipping (1,593 points). Neither passed. Our runs ranged from 587 to 13,010, far more than I had planned for, so both intervals include zero. The top run lifts our average. Without it our method would be at about 5,600, just below weight averaging.
- Our method is 45% above reproduced DIAMOND. That interval also includes zero, our method uses twice the compute, and weight averaging alone is already 38% above DIAMOND.
- I also averaged each run's last 11 saved checkpoints, which is less noisy. The order stays the same: 6,757, 5,819, 4,792 and 4,471. On this score our method is 51% above reproduced DIAMOND, with a 95% interval from +5% to +97%. The gaps to the two controls still include zero. I computed this score after seeing the result, so it is exploratory.
- Two side results. The first version of the method, which regenerates flagged steps, gave +12% on Qbert (not statistically clear). Letting the agent plan with the world model while it plays lowered the score in both versions we tried, so we stopped that idea.

3. Plan
We have had some issues with the GPU cluster, so each date below is a range.
- 11 Dec: draft with a list of what is still open. 16 Dec (latest 18 Dec): complete draft, with Krull and the extra games marked as pending.
- Between 23 and 27 Dec (latest 3 Jan): Krull, 5 runs per method.
- Between 28 Dec and 6 Jan (latest 10 Jan): the first extra game, Amidar, 3 runs each of our method and of weight averaging. So I expect scores on three games (Qbert, Krull, Amidar), not the six we first planned. BattleZone, Frostbite and KungFuMaster are at risk for 10 Jan. I will confirm by 20 Dec.
- A separate set of runs, DIAMOND on Qbert with the same extra compute as our method: 7 of 10 are finished and go into the paper.
- 14 Jan: title, abstract and full author list (authors cannot be added later). 22 Jan: final paper. Prof. Shen, your comments on the 16 December draft by 5 Jan would help most.

4. The paper
The paper leads with what the results support: a check that needs no labels and flags unreliable imagined steps, shown in a test fixed in advance on Qbert, repeated on Krull, and backed by the exploratory analysis of all 26 games. It then reports the game-score test on Qbert as it came out. Krull repeats that test on a second game and shows whether the Qbert picture holds.

I suggest a title that fits this: "Can Diffusion World Models Verify Their Own Imagination? A Label-Free Check and a Pre-Registered Test on Atari 100k". ICML allows title changes until 22 January.

Best,
Khaled
