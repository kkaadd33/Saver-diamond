Hi Prof. Shen,

Here is the updated plan for ICML 2027. The main Qbert result is computed this morning, 7 December, and I will send it to you tomorrow with the updated paper. The full draft follows on 10 December instead of 20 December.

1. Progress
- The main Qbert test is almost finished: 26 of its 27 training runs are done, and the last one ends this morning. The Krull runs are under way.
- With the method switched off, our code trains bit-for-bit like the official DIAMOND code, so differences between the Qbert groups do not come from the code.
- The paper sections that do not depend on the result are drafted.

The method is unchanged. The world model imagines the same future twice, with its current weights and with an average of its recent weights, and the agent leaves out of its learning the steps where the two disagree most. No extra network is trained, but imagination costs twice the compute. The first version, which regenerates the flagged steps (+12% on Qbert, not statistically clear), stays a side result.

2. Results so far
In quick tests on trained models, leaving out the flagged steps lowers the error on the remaining steps by about 50% on Qbert, 28% on Krull and 25% on Boxing, in every run, while random steps barely change it. Two simpler rules (skip the steps where a reward is predicted, or those with the largest imagined return) each fail on at least one game; ours helps on all three.

A stricter count corrects one line of my 29 November message. The 50% counts only the steps we keep. If we also count what the agent loses on the skipped steps, skipping makes the Qbert error about 10% worse than not skipping at all, and no better than random skipping; on Krull and Boxing it still helps a little. So the quick tests show where the errors are, and only the game scores can show whether skipping them helps.

The Qbert test compares 10 runs of our method with 10 runs that only average the weights and 7 that skip random steps. Our method and the weight averaging are also each compared with the 5 reproduced DIAMOND runs, reported but not tested. With fewer GPUs, only 27 of the 40 runs I mentioned on 20 November started before the deadline we fixed in advance (1 December), so the test now reliably detects gains of about 13 to 22% rather than 10 to 12%.

Letting the agent plan with the world model while it plays lowered the score in every version we tried, so we stopped that idea.

3. Plan
- 8 Dec: Qbert result, what it means, and the updated paper.
- 10 Dec: full draft; Krull and the extra games marked as pending.
- 8 to 18 Dec: where imagination errors occur across all 26 Atari 100k games, using DIAMOND's released models.
- About 27 Dec: Krull (5 runs per method), and DIAMOND on Qbert given the same extra compute as our method.
- By 10 Jan: four extra games (Amidar, BattleZone, Frostbite, KungFuMaster).
- 14 Jan: title, abstract and full author list (authors cannot be added later). 22 Jan: final paper. Your comments by 5 Jan would help most.
Each result goes into the draft one day after its runs end.

Since 6 December we leave more of the group's GPUs to another student, so while he has jobs we run on 5 GPUs instead of 7. On 5, only 10 of the 24 extra-game runs finish by 10 January, so the paper would have two full games instead of the six I mentioned. With 11 GPUs, Krull ends around 17 December and all six games are done by about 1 January.

4. Decision on 8 December
If our method beats both the weight averaging and the random skipping on Qbert, in the test fixed in advance, the paper leads with the method, and Krull repeats the test. If only one comparison passes, the paper asks which part (averaging, skipping or choosing the steps) moves the score. If neither passes, it explains where imagination errors come from and why fixing them in quick tests did not raise the score.

5. One question
ICML asks each paper to name one author who reviews for the conference from 24 February to 16 March; missed reviews can lead to desk rejection. That author needs an earlier main-track paper at ICML, NeurIPS, ICLR or similar, and is named at abstract registration on 14 January. Would you be willing to take this role for our paper?

Best,
Khaled
