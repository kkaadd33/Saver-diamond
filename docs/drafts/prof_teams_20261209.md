Hi Prof. Shen,

Here is the update and the plan for ICML 2027. In short: the check finds unreliable imagined steps much better than chance, in quick tests on three games, and a simpler version of it does so on 23 of the 26 Atari 100k games. On game score, our method came out highest on Qbert, about 45% above reproduced DIAMOND, but the gain over the two controls is not statistically clear. Krull is running as the second test.

Two words I use below. "Quick tests" (offline) take models that are already trained and measure how wrong their imagined futures are; they take hours. "Training runs" (online) train a new agent from scratch, about a week each, and give the game score.

1. Progress
- DIAMOND is reproduced, and the main Qbert test is finished: all 27 new training runs that started before our cut-off date are done (plus the 5 reproduced DIAMOND runs).
- Krull, the same test on a second game, is under way: 6 of its 15 runs are finished.
- The error analysis is done for all 26 Atari 100k games.
- In a short test, our code with the method switched off trains bit-for-bit like the official DIAMOND code, so differences between the Qbert groups do not come from the code.
- The paper draft has the Qbert result filled in.

The method is unchanged. The world model imagines the same future twice, with its current weights and with an average of its recent weights, and the agent leaves out of its learning the steps where the two disagree most. No extra network is trained, but imagination costs twice the compute.

2. Results

Quick tests (offline): the check picks out the bad steps.
- Leaving out the flagged steps lowers the error on the remaining steps by about 50% on Qbert, 28% on Krull and 25% on Boxing, in every run, while leaving out random steps barely changes it. The test was fixed in advance and passed on Qbert, and Krull repeated it.
- Two simpler rules (skip the steps where a reward is predicted, or those with the largest imagined return) each fail on at least one game; ours helps on all three.
- On DIAMOND's released models for all 26 games, imagination errors concentrate at reward steps in 17 games, and a simpler version of our check (the same model run twice with different random noise) picks the bad steps better than a random pick in 23 games.
- One addition to my 29 November message: these numbers count only the steps we keep. If we count the error on all steps, including the skipped ones, skipping makes the Qbert error about 10% worse, no better than skipping random steps; on Krull and Boxing it helps a little, and across the 26 games it lowers the error by about 1% in the median game. So the check shows where the errors are, and the game score has to show whether skipping them helps.

Training runs (online): highest score on Qbert, not clear against the controls.
- Average Qbert score over 100 test episodes: our method 6,350 (10 runs), weight averaging alone 6,028 (10 runs), random skipping 4,757 (7 runs), reproduced DIAMOND 4,368 (5 runs).
- The two comparisons we fixed in advance, against weight averaging (322 points) and against random skipping (1,593 points), did not pass. The scores varied between runs far more than I had planned for, so both intervals include zero. Against DIAMOND our method is 45% higher; that interval also includes zero, and our method uses twice the compute.
- A less noisy score, the average of each run's last 11 checkpoints, gives the same order: 6,757, 5,819, 4,792 and 4,471. On it our method is 51% above reproduced DIAMOND, with a 95% interval from +5% to +97%. The gaps to random skipping and to weight averaging still include zero. I computed this score after seeing the result, so it is exploratory.
- Two side results: the first version, which regenerates flagged steps, gave +12% on Qbert (not statistically clear), and letting the agent plan with the world model while it plays lowered the score in both versions we tried, so we stopped that idea.

3. Plan
We have had some issues with the GPU cluster, so each date below is a range.
- 11 Dec: draft with a list of what is still open. 16 Dec (latest 18 Dec): complete draft, with Krull and the extra games marked as pending.
- Between 23 and 27 Dec (latest 3 Jan): Krull, 5 runs per method.
- Between 28 Dec and 6 Jan (latest 10 Jan): the first extra game, Amidar, 3 runs per method. So I expect scores on three games (Qbert, Krull, Amidar), not the six I wrote on 29 November. I will confirm by 20 Dec whether BattleZone, Frostbite and KungFuMaster can also be complete by 10 Jan.
- DIAMOND on Qbert given the same extra compute as our method: 7 of 10 runs are finished and go into the paper.
- 14 Jan: title, abstract and full author list (authors cannot be added later). 22 Jan: final paper. Your comments on the 16 December draft by 5 Jan would help most.

4. The paper
As I wrote on 29 November, without a clear score gain the paper leads with the error analysis: a check that needs no labels and shows where imagination goes wrong across the 26 games, plus an honest test of whether skipping those steps raises the score. Krull decides how strongly we word the method.

I suggest a title that fits this: "Can Diffusion World Models Verify Their Own Imagination? A Label-Free Check and a Pre-Registered Test on Atari 100k". ICML allows title changes until 22 January. What do you think?

Best,
Khaled
