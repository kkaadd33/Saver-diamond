Hi Aleksandar, here's what I have.

Baselines: DIAMOND, official code (commit 5bcd159), Atari 100k, 5 seeds per game
- Boxing: done, matches the paper (25 Oct)
- Qbert: done, matches the paper (28 Oct)
- Krull: done, matches the paper (30 Oct)
- CrazyClimber: 5 seeds partway (epochs ~290-790 of 1000), paused, queued to resume
- Assault: 2 seeds partway (~230-260), 3 not started, queued
- Skipped: Pong (saturated near 21), Breakout (paper seed spread too wide)
My own method runs (SAVER and variants) are on Qbert only.

Papers I read for the experiments (arXiv ids)
- Closest to our idea: Hansen & Wang, Hallucination in World Models is Predictable and Preventable (2606.27326); Events, Not Pixels (2610.29435); Proprio (2605.28230); LP-DreamerV3 (TMLR 2026, openreview VLIzLK3CfR)
- Uncertainty in imagined rollouts: M2AC (2010.04893), STEVE (1807.01675), WIMLE (2602.14351), MACURA (ICML 2024), MOReL (2005.05951), MOPO (2005.13239), LucidWM (2609.37156), ELVIS (2605.04709), IDM (NeurIPS 2021), Probabilistic Dreaming (2603.04715), EAWM (2601.19336)
- Test-time compute for diffusion/video: Sampling headroom is not selection gain (2609.13257), DiffRS (2405.17880), WorldCache (2603.06331), Iterative Partial Refinement (2605.19317), KeyStone (2605.08638)
- World-model audits: RolloutFaith (2609.36843), Density-Guided Bootstrap Boundaries (2610.41022), DreamLedger (2608.23863), Pre-VLA (2605.22446)
- Checkpoint averaging: 2404.02241, 2306.03241

Full notes with what each paper does and doesn't do: docs/LITERATURE_20261104.md. Which games are you running, so we can split them?
