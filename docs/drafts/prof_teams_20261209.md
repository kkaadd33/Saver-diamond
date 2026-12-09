Hi Prof. Shen,

Here is the updated plan for ICML 2027:

1. Progress
- The main Qbert test is finished: all 27 training runs are done and the result is read. It did not show a clear gain for our method over weight averaging or over random skipping, so the paper takes the third route from my 29 November message (section 4 below).
- Krull, the same test on a second game, is under way: 6 of its 15 runs are finished.
- The analysis of where imagination errors occur is done for all 26 Atari 100k games.
- With the method switched off, our code trains bit-for-bit like the official DIAMOND code, so differences between the Qbert groups do not come from the code.
- The paper draft has the Qbert result filled in; the sections that do not depend on later results are drafted.

The method is unchanged. The world model imagines the same future twice, with its current weights and with an average of its recent weights, and the agent leaves out of its learning the steps where the two disagree most. No extra network is trained, but imagination costs twice the compute. The first version, which regenerates the flagged steps, stays a side result.

2. Results so far
In quick tests on trained models, leaving out the flagged steps lowers the error on the remaining steps by about 50% on Qbert, 28% on Krull and 25% on Boxing, in every run, while random steps barely change it. Two simpler rules (skip the steps where a reward is predicted, or those with the largest imagined return) each fail on at least one game; ours helps on all three.

A stricter count corrects one line of my 29 November message. The 50% counts only the steps we keep. If we also count what the agent loses on the skipped steps, skipping makes the Qbert error about 10% worse than not skipping at all, and no better than random skipping; on Krull and Boxing it still helps a little. So the quick tests show where the errors are, and only the game scores can show whether skipping them helps.

The Qbert test compared 10 runs of our method with 10 runs that only average the weights and 7 that skip random steps. The scores varied between runs far more than I had planned for, so this test could only have detected very large gains. I will send the full numbers with the draft.

On DIAMOND's released models, imagination errors concentrate at reward steps in 17 of the 26 games, and a closely related check (one model, two noise draws) finds the bad steps better than a random pick in 23 of 26.

Letting the agent plan with the world model while it plays lowered the score in every version we tried, so we stopped that idea.

3. Plan
We have had some issues with the GPU cluster, so each date below is a range.
- 11 Dec: draft with a list of what is still open. 16 Dec (latest 18 Dec): complete draft, with Krull and the extra games marked as pending.
- Between 23 and 27 Dec (latest 3 Jan): Krull, 5 runs per method.
- Between 28 Dec and 6 Jan (latest 10 Jan): the first extra game, Amidar, 3 runs per method. I will confirm by 20 Dec whether the other three (BattleZone, Frostbite, KungFuMaster) also fit before 10 Jan.
- DIAMOND on Qbert given the same extra compute as our method: 7 of 10 runs are finished and go into the paper.
- 14 Jan: title, abstract and full author list (authors cannot be added later). 22 Jan: final paper. Your comments on the 16 December draft by 5 Jan would help most.

4. Direction of the paper
Since neither comparison passed on Qbert, the paper explains where imagination errors come from and why fixing them in quick tests did not raise the score. Krull repeats the test on a second game, and its result decides how strongly the paper words the method.

Best,
Khaled
