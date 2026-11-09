# DRAFT Amendment A4 to saver_atari/PLAN_AGENT.md: disagreement-masked imagination on Qbert (NOT FILED; needs Prof. Shen's OK first)
Written 9 Nov 2026 after A16 passed offline (saver_atari/RESULT_a16.md), before any code or run exists. G1-G3 and A3.9 outcome 5 stand.

A4.1 Arms (Qbert, 5 runs each, new labels, code_saver2/, smoke first, own `case` lines):
- **dG mask, labels 100-104 (2.0x).** Imagination as Averaged (30-34). A second plain rollout with the current denoiser from the same context,
  actions and noise. Per step dG = |G^cur - G^avg| (lambda 0.95, gamma 0.985, each rollout's own expected reward and critic values). Drop the
  critic and actor loss on the top 31% of the batch's 32 x 15 steps by dG. Nothing else changes.
- **Random mask, labels 105-109 (1.0x).** As dG mask, but the 31% are drawn at random and the second rollout is skipped. Matched control.

A4.2 Tests (each Welch 95%, one-sided 0.025; "not shown" if the interval includes 0):
- **G5 (primary):** dG mask minus Averaged (30-34).  - **G6:** dG mask minus random mask.  Holm across G5 and G6.
- Reported, no gate: dG mask vs reproduced DIAMOND (5), vs 6 steps (20-29, equal compute), vs More imagination (80-84), vs SAVER (0-9).
- A pass makes "check-guided masking raises agent score on Qbert" a claim; it needs the A3.6 second game (5 + 5 new runs) to generalise.

A4.3 Priority (replaces A3.8 items 3 onward): after the 30 Qbert runs: Averaged 30-34, dG mask 100-104, random mask 105-109 interleaved
(so they run in the same weeks), then CrazyClimber reproduction, More imagination, Assault reproduction, then the A3.8 list from item 6.
Read: when all 15 are over; target 1-3 Dec, lock 4 Dec (docs/TODO.md).

A4.4 Open choices for Prof. Shen: (a) mask actor too, or critic only (LP-DreamerV3 masks critic only); default both. (b) 31% (A16 pick) or 10%
(fresh -31.8%, drops less data). (c) Name. Prior art to cite: M2AC, STEVE, LP-DreamerV3 (docs/LITERATURE_20261104.md, 9 Nov).
