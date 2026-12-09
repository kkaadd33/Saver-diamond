Hi Prof. Shen,

Here is the Qbert result and the updated plan for ICML 2027.

1. Qbert result
The test we fixed in advance did not show a gain. Average game score over 100 test episodes: our method 6,350 (10 runs), weight averaging alone 6,028 (10 runs), random skipping 4,757 (7 runs), reproduced DIAMOND 4,368 (5 runs). Against weight averaging the difference is +7.4%, with a 95% confidence interval from -51% to +66%. Against random skipping it is +36.5%, from -21% to +94%. Both intervals include zero, so neither comparison passes.

The runs of our method varied from 587 to 13,010, far more than I planned for, and the cause is not yet clear. The test could therefore only have detected very large gains. I had planned 40 Qbert runs; with fewer GPUs, 27 started before the cut-off date I had fixed.

After seeing the result I also averaged each run's last 11 saved checkpoints, which is less noisy than the final one. The order stays the same (6,757, 5,819, 4,792, 4,471). Our method is 51% above DIAMOND (+5% to +97%), but against weight averaging (+21%, -26% to +68%) and random skipping (+44%, -2% to +90%) the intervals still include zero. This score is exploratory, and our method uses twice the compute.

2. What changed in the method
The check still runs at inference time, as in our original idea: the world model imagines the same future twice, with its current weights and with an average of its recent weights, and flags the steps where the two disagree most. No extra network is trained. The fix is what changed. The numbers I sent in early November were for regenerating flagged frames at inference time, measured on prediction error. That did not carry over to game score (+12% on Qbert, not statistically clear). So since mid-November the fix is no longer at inference time: the agent skips the flagged steps while it learns.

One addition to my 29 November message. Skipping the flagged steps lowers the error on the steps we keep by about 50% on Qbert, 28% on Krull and 25% on Boxing. If we also count the error on the steps we skip, skipping makes the Qbert error about 10% worse, and on Krull and Boxing it helps only a little.

I also tested four inference-time uses of the check on trained models. None showed a gain.

3. All 26 Atari 100k games
On DIAMOND's released models, imagination errors concentrate at reward steps in 17 of 26 games, and a closely related check (one model, two noise draws) finds the bad steps better than a random pick in 23 of 26. Counting the skipped steps too, skipping by the check lowers the error by about 1% in the median game, while skipping exactly the worst steps would lower it by about 19%.

4. Plan
We are running on 4 to 5 GPUs, and outages have cost about a quarter of the run time this month, so each date has a latest bound.
- 11 Dec: draft with a list of what is still open. 16 Dec (latest 18 Dec): complete draft. As I wrote on 29 November, for this outcome the paper explains where imagination errors sit and why removing them in quick tests did not raise the score.
- Krull, the same test on a second game: 6 of its 15 runs are finished. Expected 27 Dec, latest 3 Jan.
- One extra game (Amidar, 3 runs per method): expected 6 Jan, latest 10 Jan. The other three games I mentioned (BattleZone, Frostbite, KungFuMaster) will not be complete in time on these GPUs; with 11 GPUs they would be.
- DIAMOND on Qbert with the same compute as our method: 7 of 10 runs are finished and go into the paper; I do not promise the last three.
- 14 Jan: title, abstract and full author list. 22 Jan: final paper. Your comments on the 16 December draft by 5 Jan would help most.

Best,
Khaled
