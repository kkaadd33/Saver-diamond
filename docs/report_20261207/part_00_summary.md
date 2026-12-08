# Project report: self-verifying world models, 19 June to 7 December 2026

Written 7 Dec 2026 for Khaled. Every number carries its source file. Parts 0 to 4 follow in time order; each was written from the
files by a separate writer and ends with what it could not source. Scores of Krull and the new games are unread and do not appear.

## One-page summary

**Timeline**

| Period | What we worked on | Outcome | Part |
|---|---|---|---|
| 19 Jun - 11 Sep | TinyWorlds / LPWM on Zelda and three paper transfers (a different project) | Left when Prof. Shen asked for self-verification on 11 Sep | 0 |
| 14 Sep - 3 Oct | First self-verification versions (verifier network, then no new network); MiniGrid, Heist | No gain in any study; a well-trained base left nothing to fix | 0 |
| 4 - 18 Oct | SAVER rework on Procgen Heist | Not better than a random pick; left | 1 |
| 19 Oct - 5 Nov | DIAMOND reproduced on Boxing, Qbert, Krull; first SAVER offline tests | Reproduction: no difference found on 3 games | 1 |
| 5 - 15 Nov | SAVER = flag frames and regenerate them at inference; offline series A1-A15; first Qbert agent test | Agent score +12.3%, not shown (9 Nov) | 2 |
| 15 Nov - 6 Dec | Main bet moved to the d_G skip in agent training; A4 design; ICML plan | Offline localisation holds on 3 games; charged count mixed | 3 |
| 7 Dec | The one pre-registered Qbert read; follow-ups; return to inference-time uses | Read: not shown. Six inference-time uses: none shows a gain | 4 |

**What is established** (sources in Parts 2 to 4)
- DIAMOND reproduced on three games (no difference found; 5 runs per game cannot see gaps under about 15-25%).
- The label-free check d_G finds the imagined steps with the largest return error on Qbert, Krull and Boxing (AP 0.600 on Qbert fresh
  against chance 0.31; saver_atari/RESULT_a18_audit.md).
- Imagined-return error sits at reward events (saver_atari/RESULT_a10.md).
- A best-possible 31% skip would cut charged critic-target error by 18.4% (Qbert) to 35.0% (Boxing) (saver_atari/RESULT_a20_ceiling.md).

**What is not shown**
- That skipping the flagged steps raises Qbert score: d_G skip minus averaged model +322.3 points (+7.4%), 95% [-50.7%, +65.5%];
  minus random skip +1593.2 (+36.5%), [-20.8%, +93.8%] (saver_atari/RESULT_a4.md). Compute 2.0x against 1.0x.
- That regenerating flagged frames raises score: +535.2 (+12.3%), [-285.4, +1355.8] (saver_atari/RESULT_g1.md).
- Any inference-time use of the check tested so far (table in Part 4 (d)).

**Exploratory, after the read** (cannot change the result above)
- Score over each run's last 11 checkpoints: d_G skip 6756.6, averaged 5819.3, random skip 4792.1, DIAMOND 4471.0; d_G minus DIAMOND
  +2285.5 [+228.1, +4343.0]; d_G minus averaged +937.3 [-1180.8, +3055.4] (saver_atari/RESULT_a4_last11.md).
- Averaged model minus reproduced DIAMOND +1660.2 (+38.0%), [+607.9, +2712.6]; baseline from October, not interleaved
  (saver_atari/RESULT_a4_explain.md).

**Still running:** Krull (three arms), the same-compute DIAMOND arm on Qbert, four extra games, the 26-game check analysis.

## What changed from the inference-time idea

Prof. Shen's idea (first written 14 Sep, Part 0): a check and a repair that run when the world model generates, on a frozen model.

| | Idea until 9 Nov | What runs since mid-November |
|---|---|---|
| Check | At world-model inference | The same. No extra network; the world model is never retrained |
| Fix | The world model regenerates flagged frames (inference) | The agent leaves flagged steps out of its actor-critic loss (agent training) |
| Base | Plain DIAMOND | The weight-averaged copy; 2.0x denoiser calls |

Why: the regeneration version gave +12.3% on Qbert, not shown (9 Nov). What Prof. Shen was told is in Part 3: the 29 Nov email and the
7 Dec message say flagged steps are "left out of learning"; the only plain statement that this is no longer an inference-time repair is
the 20 Nov meeting script, and the files do not record whether it was said. On 7 Dec we went back to inference-time uses and tested
them on trained models (Part 4 (d)); none showed a gain.

---

