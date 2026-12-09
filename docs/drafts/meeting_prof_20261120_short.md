# Short meeting script for Prof. Shen, Fri 20 Nov 2026 (about 2.5 minutes spoken)
Sources: RESULT.md, RESULT_qbert.md, RESULT_krull.md, saver_atari/RESULT_g1.md, saver_atari/RESULT_a16.md (l40, l46), saver_atari/RESULT_a16k.md,
saver_atari/PLAN_AGENT.md A3, A4.6'+A4.7 (l213 power), docs/ceiling_cards_20261108.md l252 (odds), docs/TODO.md (dates);
run counts from runs/qbert_saver_seed*/.run_is_over and docs/queue.txt at 20 Nov 15:55. No blinded score.

---

A quick reminder of the project. DIAMOND is a world model that imagines Atari game frames, and the agent learns to play inside that imagination instead of the real game. Sometimes the imagined frames go wrong, and the agent then learns from mistakes. My idea is to catch those bad imagined steps with a check that needs no extra trained network, and fix or skip them, so the agent plays better.

The benchmark is Atari 100k. First I reproduced DIAMOND, so we compare against real numbers. It matches the paper on three games: Boxing 93.9 against 86.9, Qbert 4368 against 4499, and Krull 8345 against 8610. Two more games, CrazyClimber and Assault, are queued.

The agent tests run on Qbert. My first method, SAVER, fixes the bad frames. Its baselines are plain DIAMOND, random fixes, to show the check matters, and DIAMOND with more denoising steps, which costs the same compute. The first comparison did not pass: SAVER scored 12% above DIAMOND, but the interval includes zero.

So I built a second method. The agent simply skips the imagined steps the check flags. Offline it halves the error in what the agent learns from on Qbert and cuts it by about a quarter on Boxing and on Krull, and it beats skipping random steps on all three games. Its agent test runs against the averaged world model and random skipping.

Where the runs are and when results come. Each run takes about a week. For SAVER, 21 of 30 runs are done, and the last ones start on 1 December. For the new method, 4 runs are done and 10 are running, and new ones keep starting until 1 December. The new method's agent result comes once, around 9 to 15 December, and the full SAVER comparison around 12 to 18 December. Experiments stop on 21 December, final numbers by 10 January, and the ICML deadline is around 22 January.

What I expect. With up to 15 runs per arm we can only see a gain of 10 to 12% or more. Before the runs began I guessed about one chance in four that the new method clearly beats the averaged model. For SAVER, I expect it not to beat the averaged model, and I wrote that prediction down before any of those runs finished.

Two questions. Do you have GPUs to add a second game? And would you like a test where the agent plans with the world model while it plays, with no retraining at all?
