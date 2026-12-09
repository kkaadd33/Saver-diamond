Hello everyone,

Alek and I have settled on a plan up to the submission date. Here it is, together with our progress. We will go through it in detail at our next meeting.

Some terms first. Quick tests (offline) take models that are already trained and measure how wrong their imagined futures are. They take hours to a few days. Error is, for each imagined step, the gap between the return the agent learns from in imagination and the same return computed from the real game. We have the real one because the world model imagines from new real episodes with the same actions. Training runs (online) train a new agent from scratch and give the game score. Each one takes several days. Reproduced DIAMOND means our own runs of the unchanged DIAMOND baseline. The two controls are weight averaging alone and random skipping. In weight averaging alone, the agent learns from a world model whose weights are an average of its recently saved checkpoints, and no step is skipped. In random skipping, random steps are skipped instead of the flagged ones. Fixed in advance means written down and dated before we had seen any of the numbers. Exploratory means not one of those tests. It decides nothing and is not a claim by itself.

In short: our check flags the steps where the world model's imagination is unreliable. It passed an offline test fixed in advance on Qbert, and Krull repeated it. Two exploratory analyses add to this. A little over half of the steps it flags (56% on Qbert, 53% on Boxing, 52.5% on Krull) are among the worst 31% of steps by error, where a random pick gets 31%. And a related check beats a random pick on 23 of the 26 Atari 100k games. On game score, our method has the highest average on Qbert, but the spread between runs is large and its lead over the two controls is not statistically clear. Krull is running as the second score test.

1. Progress
- I reproduced DIAMOND and finished the main Qbert test. All 27 new training runs (of 40 planned) that started before the cut-off date we had set are done, plus the 5 reproduced DIAMOND runs.
- Krull, the same score test on a second game, is running. 6 of its 15 runs are finished. Its offline test is done and passed.
- The error analysis covers all 26 Atari 100k games.
- In a short test, our code with the method switched off trains bit-for-bit like the official DIAMOND code, which argues against the code as a cause of differences between the Qbert groups.
- The Qbert result is in the paper draft.

The method: the world model imagines the same future twice, once with its current weights and once with an average of its recent weights (its recently saved checkpoints, newer ones weighted more). The agent then leaves out of its learning the 31% of steps in each batch where the two disagree most on the return (the flagged steps). We picked 31% among four rates on a first block of Qbert data, before the test data existed. We train no extra network, but imagination needs twice the world-model calls.

As in our original idea, the check runs at world-model inference, that is, while the world model imagines, with no labels and no trained extra network. The agent only uses imagination while it learns, so the check runs during agent training, not when the trained agent plays. Both the signal and the fix changed. The first version scored each imagined frame from the model's own denoising steps and regenerated the flagged frames. The current version compares two copies of the model and has the agent skip the flagged steps.

2. Results

Quick tests (offline): the check picks out bad steps.
- When the flagged steps are left out, the average error of the remaining steps is about 50% lower on Qbert, 28% on Krull and 25% on Boxing than the error with weight averaging and no skipping. This holds for each of the 5 reproduced DIAMOND models on every game, and leaving out random steps barely changes the error. We fixed the Qbert test in advance and it passed. Krull repeated it offline. Boxing was an extra check.
- In an exploratory re-analysis, a little over half of the steps the check flags (56% on Qbert, 53% on Boxing, 52.5% on Krull) are among the worst 31% of steps by error, where a random pick gets 31%.
- On DIAMOND's released models for all 26 games, imagination errors concentrate at reward steps (steps where the real game gives a reward) in 17 games. A related check, which runs the same model twice with different random noise, beats a random pick in 23 games. It is not our check, because a released model has no weight average. This analysis is exploratory.
- One caveat on these numbers. They count only the steps we keep. We can also count the error on all steps. A skipped step is then charged the error of the agent's own value estimate, because the agent learns nothing there. On this count, skipping makes the Qbert error about 10% worse. That is no better than skipping random steps. On Krull and Boxing it helps a little (about 4% and 9%). Across the 26 games the related check lowers the error by about 1% in the median game, and random skipping by 0%. The check tells us where the errors are. Whether skipping them helps is a question for the game score.

Training runs (online): highest average on Qbert, not clear against the controls.
- Each run's final agent plays 100 test episodes of the real game. The average Qbert score is: our method 6,350 (10 runs), weight averaging alone 6,028 (10 runs), random skipping 4,757 (7 runs), reproduced DIAMOND 4,368 (5 runs). Random skipping has 7 runs because only 7 of its 10 planned runs had started by the cut-off.
- We fixed two comparisons in advance, against weight averaging (322 points) and against random skipping (1,593 points). Neither passed. Our runs ranged from 587 to 13,010, far more than I had planned for, so both intervals include zero. The top run lifts our average. Without it our method would be at about 5,600, about 420 points below weight averaging (without its lowest run it would be at about 6,990).
- Our method is 45% above reproduced DIAMOND. That interval also includes zero, our method needs twice the world-model calls in imagination, and weight averaging alone is already 38% above reproduced DIAMOND.
- I also averaged each run's last 11 saved checkpoints, which rests on 11 times more test episodes per run. The order stays the same: 6,757, 5,819, 4,792 and 4,471. On this score our method is 51% above reproduced DIAMOND, with a 95% interval from +5% to +97%. The gaps to the two controls still include zero. I computed this score after seeing the result, so it is exploratory.
- Two side results. The first version of the method, which regenerates flagged steps, scored 12% above reproduced DIAMOND on Qbert (5 runs each, not statistically clear). Letting the agent plan with the world model while it plays lowered the score in all four versions we tried, so we stopped that idea.

3. Plan
We have had some issues with the GPU cluster, so the draft and run dates below come with a latest date.
- 11 Dec: draft with a list of what is still open. 16 Dec (latest 18 Dec): complete draft, with Krull and the extra games marked as pending.
- Around 27 Dec (latest 3 Jan): Krull, 5 runs per method.
- Around 6 Jan (latest 10 Jan): the first extra game, Amidar, 3 runs each of our method and of weight averaging. So I expect scores on three games (Qbert, Krull, Amidar), not the six we first planned. BattleZone, Frostbite and KungFuMaster will probably not be complete by 10 Jan. The paper would list them as incomplete, with their run counts.
- A separate set of runs, DIAMOND on Qbert with the same extra compute as our method: 7 of 10 are finished and go into the paper.
- 14 Jan: title, abstract and full author list. 22 Jan: final paper. Prof. Shen, your comments on the 16 Dec draft by 5 Jan would help most.

4. The paper
The paper leads with what the results support: a check that needs no labels and flags unreliable imagined steps. We show it in an offline test fixed in advance on Qbert and repeated on Krull. An exploratory analysis of a related check on all 26 games supports it (it beats a random pick in 23). The paper then reports the game-score test on Qbert as it came out. The Krull score test repeats that test on a second game. With 5 runs per method it gives a second estimate, and by the rule we set in advance it cannot support a claim by itself.

I suggest a working title, with the final wording after the Krull result: "Can Diffusion World Models Verify Their Own Imagination? Label-Free Checking and Repair of Imagined Rollouts for Model-Based RL". ICML allows title changes until 22 January.

Best,
Khaled
